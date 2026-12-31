"""Tests for the phone page in docs/ (index.html, app.js, booking.js, restaurants.js).

Run them from the project folder, together with the other tests:
    python -m unittest discover -s tests -v

The page works out the booking link and the cheat sheet in JavaScript. WebAnswersTest runs
docs/booking.js with Node (https://nodejs.org) and compares its answers with
book_restaurant.py. Without Node on the computer those tests are skipped; on GitHub
Actions they must run.
"""
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import unittest
from datetime import date
from html.parser import HTMLParser

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import book_restaurant
import build_web
import restaurants

DOCS = os.path.join(ROOT, "docs")
NODE = shutil.which("node")
ON_GITHUB = os.environ.get("GITHUB_ACTIONS") == "true"

DINING_TIME, PARTY_SIZE = "19:00", 2
# A Saturday, a day whose 60 days ahead cross New Year, and one whose 60 days cross 29 February.
DAYS = ["2027-01-09", "2026-12-31", "2028-02-28"]


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as file:
        return file.read()


class Page(HTMLParser):
    """Collects the tags of an HTML file as (name, {attribute: value}) pairs."""

    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def all(self, name):
        return [attributes for tag, attributes in self.tags if tag == name]


def the_page():
    page = Page()
    page.feed(read("docs", "index.html"))
    return page


class WebListTest(unittest.TestCase):
    def test_the_list_the_page_reads_is_up_to_date(self):
        # Fails after restaurants.py changed and nobody ran: python tools/build_web.py
        self.assertEqual(read("docs", "restaurants.js"), build_web.page_text(),
                         "docs/restaurants.js is out of date. Run: python tools/build_web.py")

    def test_the_list_holds_what_the_exe_offers(self):
        data = build_web.page_data()
        self.assertEqual(data["restaurants"], restaurants.RESTAURANTS)
        self.assertEqual(data["groups"], restaurants.GROUPS)
        self.assertEqual(data["times"], book_restaurant.TIMES)
        self.assertEqual(data["maxPartySize"], book_restaurant.MAX_PARTY_SIZE)
        self.assertEqual(data["daysAhead"], book_restaurant.BOOKING_DAYS_AHEAD)
        self.assertEqual(set(data["channelNames"]), {each["channel"] for each in restaurants.RESTAURANTS})


class WebPageFilesTest(unittest.TestCase):
    def test_the_page_loads_only_its_own_files(self):
        page = the_page()
        loaded = ([each["src"] for each in page.all("script")] + [each["href"] for each in page.all("link")]
                  + [each["src"] for each in page.all("img")])
        self.assertIn("restaurants.js", loaded)
        self.assertIn("booking.js", loaded)
        self.assertIn("app.js", loaded)
        for name in loaded:
            with self.subTest(file=name):
                self.assertNotRegex(name, r"^(\w+:|//|/)")   # no other site, no other folder
                self.assertTrue(os.path.isfile(os.path.join(DOCS, name)))
        # No script written into the page itself: the rule below would refuse to run it.
        self.assertTrue(all("src" in each for each in page.all("script")))

    def test_the_page_cannot_send_anything(self):
        rules = [each["content"] for each in the_page().all("meta")
                 if each.get("http-equiv") == "Content-Security-Policy"]
        self.assertEqual(len(rules), 1)
        self.assertIn("default-src 'none'", rules[0])
        self.assertNotIn("connect-src", rules[0])      # with the line above: no requests at all
        self.assertIn("form-action 'none'", rules[0])
        self.assertNotIn("unsafe", rules[0])
        for name in ("app.js", "booking.js"):
            with self.subTest(file=name):
                self.assertNotRegex(read("docs", name),
                                    r"fetch\(|XMLHttpRequest|sendBeacon|WebSocket|EventSource|geolocation|cookie")

    def test_the_page_is_laid_out_for_a_phone(self):
        page = the_page()
        self.assertEqual(page.all("html")[0]["lang"], "zh-Hant")
        viewports = [each["content"] for each in page.all("meta") if each.get("name") == "viewport"]
        self.assertEqual(len(viewports), 1)
        self.assertIn("width=device-width", viewports[0])
        self.assertNotIn("user-scalable=no", viewports[0])   # people may still zoom in
        # iPhones zoom the whole page in when a box with text smaller than 16px is tapped.
        size = re.search(r"\nselect \{[^}]*font-size: (\d+)px", read("docs", "app.css"))
        self.assertGreaterEqual(int(size.group(1)), 16)

    def test_links_to_other_sites_open_in_a_new_tab_without_passing_anything_on(self):
        page = the_page()
        for link in page.all("a"):
            if link.get("target") == "_blank":
                with self.subTest(link=link.get("id") or link.get("href")):
                    self.assertIn("noopener", link["rel"])
                    self.assertIn("noreferrer", link["rel"])
        self.assertIn('rel = "noopener noreferrer"', read("docs", "app.js"))

    def test_every_part_of_the_page_the_script_asks_for_is_there(self):
        ids = {each["id"] for tag, each in the_page().tags if "id" in each}
        asked = set(re.findall(r'byId\("([\w-]+)"\)', read("docs", "app.js")))
        self.assertTrue(asked)
        self.assertEqual(asked - ids, set())

    def test_the_home_screen_icons_are_the_sizes_they_say(self):
        page = the_page()
        manifests = [each["href"] for each in page.all("link") if each.get("rel") == "manifest"]
        self.assertEqual(manifests, ["app.webmanifest"])
        manifest = json.loads(read("docs", "app.webmanifest"))
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual(manifest["start_url"], "./")        # works under /book_restaurant/ on GitHub Pages
        icons = [(each["src"], each["sizes"]) for each in manifest["icons"]]
        icons += [(each["href"], "180x180") for each in page.all("link") if each.get("rel") == "apple-touch-icon"]
        self.assertGreaterEqual(len(icons), 3)
        for name, sizes in icons:
            with self.subTest(icon=name):
                with open(os.path.join(DOCS, name), "rb") as file:
                    header = file.read(24)
                self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n")
                self.assertEqual("%sx%s" % struct.unpack(">II", header[16:24]), sizes)

    def test_github_pages_serves_the_folder_as_it_is(self):
        # Without this empty file GitHub Pages runs the folder through Jekyll first.
        # One in docs/ and one in the top folder: Pages can be set to publish either of them.
        self.assertTrue(os.path.isfile(os.path.join(DOCS, ".nojekyll")))
        self.assertTrue(os.path.isfile(os.path.join(ROOT, ".nojekyll")))

    def test_the_short_address_leads_to_the_page(self):
        # When Pages publishes the top folder, the phone page sits at .../book_restaurant/docs/.
        # index.html in the top folder sends .../book_restaurant/ there, so one address works either way.
        door = Page()
        door.feed(read("index.html"))
        forwards = [each["content"] for each in door.all("meta") if each.get("http-equiv") == "refresh"]
        self.assertEqual(forwards, ["0; url=docs/"])
        self.assertEqual([each["href"] for each in door.all("a")], ["docs/"])   # for a browser that does not forward
        self.assertEqual(door.all("script"), [])
        self.assertEqual([each["href"] for each in door.all("link")], ["docs/"])
        self.assertEqual(door.all("img"), [])


class WebAnswersTest(unittest.TestCase):
    """docs/booking.js, run with Node, against book_restaurant.py."""

    @classmethod
    def setUpClass(cls):
        if NODE is None:
            if ON_GITHUB:
                raise AssertionError("Node is missing on GitHub Actions, so the phone page went unchecked.")
            raise unittest.SkipTest("Node is not installed, so docs/booking.js cannot be run here.")
        done = subprocess.run([NODE, os.path.join(ROOT, "tests", "web_values.js"), DINING_TIME, str(PARTY_SIZE)] + DAYS,
                              capture_output=True, encoding="utf-8", timeout=60)
        if done.returncode != 0:
            raise AssertionError("tests/web_values.js failed:\n%s" % done.stderr)
        cls.printed = json.loads(done.stdout)

    def each_day(self):
        for answer in self.printed["answers"]:
            yield date.fromisoformat(answer["day"]), answer

    def each_restaurant(self):
        for day, answer in self.each_day():
            for place, web in zip(restaurants.RESTAURANTS, answer["restaurants"]):
                self.assertEqual(web["name"], place["name"])
                yield day, place, web

    def test_node_read_the_same_list(self):
        self.assertEqual(self.printed["data"], json.loads(json.dumps(build_web.page_data())))
        self.assertEqual([answer["day"] for answer in self.printed["answers"]], DAYS)

    def test_the_days_offered_are_the_same(self):
        for day, answer in self.each_day():
            with self.subTest(day=answer["day"]):
                self.assertEqual(answer["dayText"], book_restaurant.day_text(day))
                self.assertEqual(answer["weekday"], day.weekday())
                self.assertEqual(answer["days"], [each.isoformat() for each in book_restaurant.bookable_days(day)])
                self.assertEqual(answer["nearest"], [book_restaurant.next_dining_day(day, weekday).isoformat()
                                                     for weekday in range(7)])

    def test_text_that_is_not_a_date_is_refused(self):
        self.assertEqual(self.printed["notDates"], [None] * 5)

    def test_the_booking_page_is_the_one_the_exe_opens(self):
        for day, place, web in self.each_restaurant():
            with self.subTest(restaurant=place["name"], day=day.isoformat()):
                if place["channel"] == restaurants.PHONE:
                    self.assertEqual(web["bookingUrl"], "")
                else:
                    self.assertEqual(web["bookingUrl"],
                                     book_restaurant.booking_url(place, day, DINING_TIME, PARTY_SIZE))
                self.assertEqual(web["mapsUrl"], book_restaurant.maps_url(place))

    def test_the_sentence_to_say_is_the_same(self):
        for day, answer in self.each_day():
            self.assertEqual(answer["message"], book_restaurant.booking_message(day, DINING_TIME, PARTY_SIZE))

    def test_the_dial_link_holds_the_phone_number_and_nothing_else(self):
        for day, place, web in self.each_restaurant():
            self.assertEqual(web["telUrl"], "tel:" + place["phone"].replace("-", ""))
            self.assertRegex(web["telUrl"], r"^tel:0\d{8,9}$")

    def test_a_phone_only_restaurant_gets_a_button_that_dials(self):
        for day, place, web in self.each_restaurant():
            if place["channel"] != restaurants.PHONE:
                continue
            with self.subTest(restaurant=place["name"]):
                sheet = web["sheet"]
                self.assertEqual(sheet["action"], {"kind": "call", "label": "撥電話 " + place["phone"],
                                                   "href": web["telUrl"]})
                lines = [line for step in sheet["steps"] for line in step["lines"]]
                self.assertIn({"name": "訊息", "value": book_restaurant.booking_message(day, DINING_TIME, PARTY_SIZE),
                               "copy": True, "call": ""}, lines)

    def test_a_line_restaurant_gets_the_sentence_first_and_then_the_chat(self):
        for day, place, web in self.each_restaurant():
            if place["channel"] != restaurants.LINE:
                continue
            with self.subTest(restaurant=place["name"]):
                sheet = web["sheet"]
                self.assertEqual(sheet["action"], {"kind": "line", "label": "打開 LINE", "href": place["url"]})
                first = sheet["steps"][0]["lines"][0]
                self.assertEqual((first["name"], first["copy"]), ("訊息", True))
                self.assertEqual(first["value"], book_restaurant.booking_message(day, DINING_TIME, PARTY_SIZE))

    def test_a_booking_page_lists_what_to_choose_and_ends_with_the_phone(self):
        for day, place, web in self.each_restaurant():
            if place["channel"] not in restaurants.BOOKING_PAGE_CHANNELS:
                continue
            with self.subTest(restaurant=place["name"]):
                sheet = web["sheet"]
                self.assertEqual(sheet["action"], {"kind": "page", "label": "打開訂位頁", "href": web["bookingUrl"]})
                first, last = sheet["steps"][0], sheet["steps"][-1]
                self.assertEqual([(line["name"], line["value"]) for line in first["lines"]],
                                 [("人數", "%s 位" % PARTY_SIZE), ("日期", book_restaurant.day_text(day)),
                                  ("時間", DINING_TIME)])
                self.assertEqual(first["note"], place["hint"])
                # Only OpenTable shows the three already filled in.
                self.assertEqual("帶入" in first["title"], place["channel"] == restaurants.OPENTABLE)
                self.assertEqual(last["lines"], [{"name": "電話", "value": place["phone"], "copy": False,
                                                  "call": web["telUrl"]}])

    def test_every_cheat_sheet_can_be_drawn(self):
        for day, place, web in self.each_restaurant():
            with self.subTest(restaurant=place["name"]):
                sheet = web["sheet"]
                self.assertTrue(sheet["action"]["label"])
                self.assertRegex(sheet["action"]["href"], r"^(https://|tel:)")
                self.assertTrue(1 <= len(sheet["steps"]) <= 6)      # the page has six circled numbers
                for step in sheet["steps"]:
                    self.assertTrue(step["title"])
                    for line in step["lines"]:
                        self.assertTrue(line["name"] and line["value"])
                        self.assertFalse(line["copy"] and line["call"])   # one button per line


class NothingPersonalInThePageTest(unittest.TestCase):
    """The page holds no booker's name, phone or e-mail: the person types them on the booking page."""

    def test_the_page_has_no_mobile_number_or_email(self):
        restaurant_phones = {each["phone"] for each in restaurants.RESTAURANTS}
        files = [("docs", name) for name in sorted(os.listdir(DOCS))
                 if name.endswith((".html", ".js", ".css", ".webmanifest"))]
        files += [("index.html",), ("tools", "build_web.py"), ("tests", "web_values.js")]
        self.assertGreaterEqual(len(files), 8)
        for parts in files:
            text = read(*parts)
            with self.subTest(file="/".join(parts)):
                mobiles = set(re.findall(r"(?<!\d)09\d{2}-?\d{3}-?\d{3}(?!\d)", text)) - restaurant_phones
                self.assertEqual(mobiles, set())
                self.assertEqual(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text), [])


if __name__ == "__main__":
    unittest.main()
