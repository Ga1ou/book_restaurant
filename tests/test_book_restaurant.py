"""Tests for the parts of the script that do not need a browser or a window.

Run them from the project folder:
    python -m unittest discover -s tests -v
"""
import io
import logging
import os
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from unittest import mock
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import book_restaurant
import booking_window
import restaurants

SATURDAY = date(2027, 1, 9)


def a_restaurant(channel):
    """The first restaurant on the list that takes bookings this way."""
    return next(each for each in restaurants.RESTAURANTS if each["channel"] == channel)


class BookRestaurantTestCase(unittest.TestCase):
    """Puts the settings and file locations back after each test."""

    def setUp(self):
        self.settings_before = book_restaurant.current_settings()
        self.files_before = (book_restaurant.SETTINGS_FILE, book_restaurant.LOG_FILE)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        book_restaurant.SETTINGS_FILE = os.path.join(folder.name, "settings.ini")
        book_restaurant.LOG_FILE = os.path.join(folder.name, "logs", "book_restaurant.log")

    def tearDown(self):
        book_restaurant.apply_settings(self.settings_before)
        book_restaurant.SETTINGS_FILE, book_restaurant.LOG_FILE = self.files_before
        # main() starts a log file in the temporary folder. Close it, or Windows cannot delete the folder.
        for handler in logging.getLogger().handlers[:]:
            handler.close()
            logging.getLogger().removeHandler(handler)


class RestaurantListTest(unittest.TestCase):
    def test_two_lists_of_19(self):
        self.assertEqual(len(restaurants.RESTAURANTS), 38)
        for group in restaurants.GROUPS:
            self.assertEqual(len(restaurants.restaurants_in(group)), 19)
        self.assertEqual(restaurants.restaurants_in(), restaurants.RESTAURANTS)

    def test_names_are_unique_and_can_be_found(self):
        names = [each["name"] for each in restaurants.RESTAURANTS]
        self.assertEqual(len(set(names)), len(names))
        for name in names:
            self.assertEqual(restaurants.find_restaurant(name)["name"], name)
        self.assertIsNone(restaurants.find_restaurant("沒有這家店"))

    def test_every_line_is_complete(self):
        for each in restaurants.RESTAURANTS:
            with self.subTest(restaurant=each["name"]):
                self.assertIn(each["group"], restaurants.GROUPS)
                self.assertIn(each["channel"], restaurants.CHANNEL_NAMES)
                self.assertTrue(each["area"])
                self.assertRegex(each["phone"], r"^0\d{1,3}-\d{3,4}-\d{3,4}$")
                self.assertRegex(each["cid"], r"^\d{15,20}$")

    def test_only_phone_restaurants_have_no_link(self):
        for each in restaurants.RESTAURANTS:
            with self.subTest(restaurant=each["name"]):
                if each["channel"] == restaurants.PHONE:
                    self.assertEqual(each["url"], "")
                else:
                    self.assertTrue(each["url"].startswith("https://"))

    def test_links_go_to_the_site_their_channel_names(self):
        hosts = {restaurants.INLINE: "inline.app", restaurants.OPENTABLE: "www.opentable.com.tw",
                 restaurants.GOOGLE: "www.google.com", restaurants.ODDLE: "reserve.oddle.me",
                 restaurants.LINE: "lin.ee"}
        for each in restaurants.RESTAURANTS:
            if each["channel"] in hosts:
                with self.subTest(restaurant=each["name"]):
                    self.assertEqual(urlsplit(each["url"]).hostname, hosts[each["channel"]])

    def test_how_many_take_bookings_each_way(self):
        counts = {}
        for each in restaurants.RESTAURANTS:
            counts[each["channel"]] = counts.get(each["channel"], 0) + 1
        self.assertEqual(counts, {restaurants.INLINE: 14, restaurants.PHONE: 12, restaurants.GOOGLE: 5,
                                  restaurants.OPENTABLE: 2, restaurants.LINE: 2, restaurants.WEBSITE: 2,
                                  restaurants.ODDLE: 1})  # the numbers the README gives


class DatesTest(BookRestaurantTestCase):
    def test_the_window_offers_today_and_the_60_days_after(self):
        days = book_restaurant.bookable_days(date(2026, 12, 31))
        self.assertEqual(days[0], date(2026, 12, 31))
        self.assertEqual(days[-1], date(2027, 3, 1))
        self.assertEqual(len(days), 61)

    def test_nearest_day_of_a_weekday(self):
        thursday = date(2026, 12, 31)
        self.assertEqual(book_restaurant.next_dining_day(thursday, weekday=5), date(2027, 1, 2))
        self.assertEqual(book_restaurant.next_dining_day(thursday, weekday=3), thursday)  # today counts
        self.assertEqual(book_restaurant.next_dining_day(thursday, weekday=2), date(2027, 1, 6))

    def test_the_nearest_day_can_always_be_chosen(self):
        for offset in range(14):
            today = date(2026, 12, 1 + offset)
            for weekday in range(7):
                self.assertIn(book_restaurant.next_dining_day(today, weekday), book_restaurant.bookable_days(today))

    def test_weekday_defaults_to_the_setting(self):
        book_restaurant.apply_settings({**self.settings_before, "dining_weekday": 6})
        self.assertEqual(book_restaurant.next_dining_day(date(2026, 12, 31)), date(2027, 1, 3))

    def test_a_day_is_written_with_its_weekday(self):
        self.assertEqual(book_restaurant.day_text(SATURDAY), "01/09（週六）")


class SettingsTest(BookRestaurantTestCase):
    def test_the_defaults_are_valid(self):
        book_restaurant.check_settings(self.settings_before)
        self.assertEqual(self.settings_before["party_size"], 2)
        self.assertEqual(self.settings_before["dining_time"], "19:00")
        self.assertEqual(self.settings_before["dining_weekday"], 5)

    def test_the_default_restaurant_has_a_booking_page(self):
        default = restaurants.find_restaurant(self.settings_before["restaurant"])
        self.assertNotEqual(default["channel"], restaurants.PHONE)

    def test_bad_settings_are_refused(self):
        for change in ({"party_size": 0}, {"party_size": 13}, {"dining_weekday": 7}, {"dining_time": "03:00"},
                       {"dining_time": "9:00"}, {"restaurant": "沒有這家店"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                book_restaurant.check_settings({**self.settings_before, **change})

    def test_no_settings_file_means_none(self):
        self.assertIsNone(book_restaurant.read_settings_file())

    def test_settings_are_read_back_as_written(self):
        settings = {"restaurant": "山男 現代居酒屋", "party_size": 6, "dining_weekday": 4, "dining_time": "18:30"}
        book_restaurant.write_settings_file(settings)
        self.assertEqual(book_restaurant.read_settings_file(), settings)

    def test_a_bad_settings_file_is_refused(self):
        for line in ("party_size = many", "party_size = 99", "restaurant = 沒有這家店"):
            with self.subTest(line=line):
                with open(book_restaurant.SETTINGS_FILE, "w", encoding="utf-8") as file:
                    file.write("[booking]\n%s\n" % line)
                with self.assertRaises(ValueError):
                    book_restaurant.read_settings_file()


class BookingPageTest(BookRestaurantTestCase):
    def test_inline_only_gets_the_language(self):
        place = a_restaurant(restaurants.INLINE)
        self.assertEqual(book_restaurant.booking_url(place, SATURDAY, "19:00", 2), place["url"] + "?language=zh-tw")

    def test_opentable_gets_the_party_size_date_and_time(self):
        place = a_restaurant(restaurants.OPENTABLE)
        address = urlsplit(book_restaurant.booking_url(place, SATURDAY, "18:30", 4))
        self.assertEqual(address._replace(query="").geturl(), place["url"])
        self.assertEqual(parse_qs(address.query), {"covers": ["4"], "dateTime": ["2027-01-09T18:30"]})

    def test_the_other_booking_pages_open_as_they_are(self):
        for channel in (restaurants.GOOGLE, restaurants.ODDLE, restaurants.WEBSITE, restaurants.LINE):
            place = a_restaurant(channel)
            with self.subTest(channel=channel):
                self.assertEqual(book_restaurant.booking_url(place, SATURDAY, "19:00", 2), place["url"])

    def test_a_phone_only_restaurant_opens_on_google_maps(self):
        place = a_restaurant(restaurants.PHONE)
        self.assertEqual(book_restaurant.booking_url(place, SATURDAY, "19:00", 2),
                         "https://www.google.com/maps?cid=" + place["cid"])

    def test_the_message_says_when_and_how_many(self):
        self.assertEqual(book_restaurant.booking_message(SATURDAY, "19:00", 2), "您好，我想訂位：01/09（週六）19:00，2 位。")


class CheatSheetTest(BookRestaurantTestCase):
    def copy_values(self, steps):
        return [value for step in steps for _, value, copy in step["lines"] if copy]

    def test_a_booking_page_lists_what_to_choose_and_the_phone(self):
        place = a_restaurant(restaurants.INLINE)
        steps = book_restaurant.cheat_sheet_steps(place, SATURDAY, "19:00", 2)
        self.assertEqual(steps[0]["title"], "在網頁上選這些")
        self.assertEqual(steps[0]["lines"], [("人數", "2 位", False), ("日期", "01/09（週六）", False),
                                             ("時間", "19:00", False)])
        self.assertEqual(self.copy_values(steps), [place["phone"]])

    def test_opentable_asks_to_check_what_the_page_already_shows(self):
        steps = book_restaurant.cheat_sheet_steps(a_restaurant(restaurants.OPENTABLE), SATURDAY, "19:00", 2)
        self.assertEqual(steps[0]["title"], "網頁已帶入這些，請核對")

    def test_a_hint_is_shown_with_the_first_step(self):
        place = restaurants.find_restaurant("GUMGUM Beer & Wings 剛剛信義本店")
        steps = book_restaurant.cheat_sheet_steps(place, SATURDAY, "19:00", 2)
        self.assertIn("信義本店", steps[0]["note"])

    def test_line_and_phone_get_a_sentence_to_copy(self):
        message = book_restaurant.booking_message(SATURDAY, "19:00", 2)
        for channel in (restaurants.LINE, restaurants.PHONE):
            place = a_restaurant(channel)
            with self.subTest(channel=channel):
                copied = self.copy_values(book_restaurant.cheat_sheet_steps(place, SATURDAY, "19:00", 2))
                self.assertCountEqual(copied, [message, place["phone"]])

    def test_every_restaurant_has_a_cheat_sheet_the_window_can_draw(self):
        for place in restaurants.RESTAURANTS:
            with self.subTest(restaurant=place["name"]):
                steps = book_restaurant.cheat_sheet_steps(place, SATURDAY, "19:00", 2)
                self.assertLessEqual(len(steps), len(booking_window.CIRCLED))
                for step in steps:
                    self.assertEqual(set(step), {"title", "lines", "note"})
                    self.assertTrue(step["title"])

    def test_the_line_under_the_restaurant_box(self):
        place = restaurants.find_restaurant("山男 現代居酒屋")
        self.assertEqual(booking_window.restaurant_summary(place), "台北大安區　｜　inline 線上訂位　｜　02-2704-0200")


class OpenBookingTest(BookRestaurantTestCase):
    def test_the_page_is_handed_to_the_default_browser(self):
        place = a_restaurant(restaurants.INLINE)
        with mock.patch("book_restaurant.webbrowser.open", return_value=True) as opened:
            self.assertFalse(book_restaurant.open_booking(place, SATURDAY, "19:00", 2, show_cheat_sheet=False))
        opened.assert_called_once_with(place["url"] + "?language=zh-tw", new=2)

    def run_with_window(self, answers, sheet_answers):
        """Run main() with --setup; the two windows answer what the lists say, in turn."""
        with mock.patch("book_restaurant.webbrowser.open", return_value=True) as opened, \
                mock.patch("booking_window.ask_booking", side_effect=answers) as asked, \
                mock.patch("booking_window.show_cheat_sheet", side_effect=sheet_answers) as sheet, \
                mock.patch.object(sys, "argv", ["book_restaurant.py", "--setup"]), \
                mock.patch("book_restaurant.date") as today:
            today.today.return_value = date(2026, 12, 31)
            exit_code = book_restaurant.main()
        return exit_code, opened, asked, sheet

    def test_back_on_the_cheat_sheet_returns_to_the_window(self):
        first = {"restaurant": "de nuit", "party_size": 4, "day_index": 9, "dining_time": "18:30"}
        second = {"restaurant": "鳥哲 燒物專門店", "party_size": 4, "day_index": 9, "dining_time": "18:30"}
        exit_code, opened, asked, sheet = self.run_with_window([first, second], [True, False])
        self.assertEqual(exit_code, 0)
        self.assertEqual([call.args[0] for call in opened.call_args_list],
                         ["https://inline.app/booking/denuit/denuit?language=zh-tw",
                          "https://www.opentable.com.tw/restaurant/profile/178766?covers=4&dateTime=2027-01-09T18%3A30"])
        self.assertEqual(sheet.call_count, 2)
        # The window comes back showing what was chosen the first time.
        settings, day_texts, day_index = asked.call_args_list[1].args[:3]
        self.assertEqual((settings["restaurant"], settings["party_size"], settings["dining_time"]),
                         ("de nuit", 4, "18:30"))
        self.assertEqual(day_texts[day_index], "01/09（週六）")
        # The file keeps the last choice.
        self.assertEqual(book_restaurant.read_settings_file()["restaurant"], "鳥哲 燒物專門店")

    def test_cancel_after_going_back_opens_nothing_more(self):
        first = {"restaurant": "de nuit", "party_size": 2, "day_index": 2, "dining_time": "19:00"}
        exit_code, opened, asked, sheet = self.run_with_window([first, None], [True])
        self.assertEqual(exit_code, 0)
        self.assertEqual(opened.call_count, 1)
        self.assertEqual(asked.call_count, 2)

    def test_closing_the_cheat_sheet_ends_the_program(self):
        first = {"restaurant": "de nuit", "party_size": 2, "day_index": 2, "dining_time": "19:00"}
        exit_code, opened, asked, sheet = self.run_with_window([first], [False])
        self.assertEqual(exit_code, 0)
        self.assertEqual((opened.call_count, asked.call_count, sheet.call_count), (1, 1, 1))

    def test_no_window_uses_the_settings_file(self):
        book_restaurant.write_settings_file({"restaurant": "de nuit", "party_size": 4, "dining_weekday": 5,
                                             "dining_time": "18:30"})
        with mock.patch("book_restaurant.webbrowser.open", return_value=True) as opened, \
                mock.patch.object(sys, "argv", ["book_restaurant.py", "2027/01/09"]), \
                mock.patch("book_restaurant.date") as today:
            today.today.return_value = date(2026, 12, 31)
            self.assertEqual(book_restaurant.main(), 0)
        opened.assert_called_once_with("https://inline.app/booking/denuit/denuit?language=zh-tw", new=2)

    def test_a_day_too_far_away_is_refused(self):
        with mock.patch("book_restaurant.webbrowser.open") as opened, \
                mock.patch.object(sys, "argv", ["book_restaurant.py", "2027/12/31"]), \
                mock.patch("book_restaurant.date") as today:
            today.today.return_value = date(2026, 12, 31)
            self.assertEqual(book_restaurant.main(), 1)
        opened.assert_not_called()

    def test_a_date_that_is_not_a_date_is_refused(self):
        with mock.patch("book_restaurant.webbrowser.open") as opened, \
                mock.patch.object(sys, "argv", ["book_restaurant.py", "next saturday"]):
            self.assertEqual(book_restaurant.main(), 1)
        opened.assert_not_called()

    def test_list_prints_every_restaurant_and_opens_nothing(self):
        printed = io.StringIO()
        with mock.patch("book_restaurant.webbrowser.open") as opened, \
                mock.patch.object(sys, "argv", ["book_restaurant.py", "--list"]), redirect_stdout(printed):
            self.assertEqual(book_restaurant.main(), 0)
        opened.assert_not_called()
        for place in restaurants.RESTAURANTS:
            self.assertIn(place["name"], printed.getvalue())


class NothingPersonalTest(unittest.TestCase):
    """The repository holds no booker's name, phone or e-mail: the person types them on the page."""

    def test_the_source_has_no_mobile_number_or_email(self):
        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
        restaurant_phones = {each["phone"] for each in restaurants.RESTAURANTS}
        for name in ("book_restaurant.py", "booking_window.py", "restaurants.py"):
            with open(os.path.join(folder, name), encoding="utf-8") as file:
                text = file.read()
            with self.subTest(file=name):
                mobiles = set(re.findall(r"(?<!\d)09\d{2}-?\d{3}-?\d{3}(?!\d)", text)) - restaurant_phones
                self.assertEqual(mobiles, set())
                self.assertEqual(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text), [])


if __name__ == "__main__":
    unittest.main()
