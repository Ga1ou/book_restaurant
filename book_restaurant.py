"""Help a person book a table at one of their favourite restaurants.

What the script does, in order:
1. Asks in a window which restaurant, how many people, which day and what time.
2. Opens that restaurant's booking page in the person's own browser, the same as
   clicking a bookmark. Restaurants that only take phone calls get their Google Maps page.
3. Shows a cheat sheet: what to choose on the page, the phone number, and a ready-made
   sentence for restaurants that take bookings by LINE or by phone, with copy buttons.

   「上一步」 on the cheat sheet goes back to the window, to choose another restaurant or time.

The person does everything on the page and presses the final button. The script does not
control the browser, does not get around verification, and does not retry for a table.
"""
import argparse
import configparser
import logging
import os
import sys
import webbrowser
from datetime import date, datetime, timedelta
from urllib.parse import urlencode

from restaurants import (BOOKING_PAGE_CHANNELS, CHANNEL_NAMES, GROUPS, INLINE, LINE, OPENTABLE, PHONE,
                         RESTAURANTS, find_restaurant, restaurants_in)

# ---- What to book (the defaults; the window replaces them) --------------------
# The first restaurant on the list that has a booking page.
RESTAURANT = next(each["name"] for each in RESTAURANTS if each["channel"] != PHONE)
PARTY_SIZE = 2
DINING_WEEKDAY = 5          # Monday is 0, so 5 is Saturday
DINING_TIME = "19:00"

MAX_PARTY_SIZE = 12
# Every half hour from 11:00 to 21:30. Each restaurant offers its own times on its page.
TIMES = ["%02d:%02d" % (hour, minute) for hour in range(11, 22) for minute in (0, 30)]
# How far ahead the window lets a person choose. Restaurants open their calendars
# 14 to 60 days ahead, each its own way, so a day listed here may not be on sale yet.
BOOKING_DAYS_AHEAD = 60

WEEKDAYS = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"]  # index is date.weekday()

# The folder that holds settings.ini and logs/. Packaged as an .exe (PyInstaller),
# __file__ points into a temporary folder, so use the folder of the .exe instead.
FROZEN = getattr(sys, "frozen", False)
APP_DIR = os.path.dirname(sys.executable if FROZEN else os.path.abspath(__file__))
SETTINGS_FILE = os.path.join(APP_DIR, "settings.ini")
LOG_FILE = os.path.join(APP_DIR, "logs", "book_restaurant.log")

logger = logging.getLogger("book_restaurant")


def set_up_logging():
    """Log to the console and to logs/book_restaurant.log."""
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    handlers = [logging.FileHandler(LOG_FILE, encoding="utf-8")]
    if sys.stdout is not None:
        handlers.append(logging.StreamHandler(sys.stdout))
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s", handlers=handlers)


# ---- Settings -------------------------------------------------------------------

def current_settings():
    return {"restaurant": RESTAURANT, "party_size": PARTY_SIZE, "dining_weekday": DINING_WEEKDAY,
            "dining_time": DINING_TIME}


def check_settings(settings):
    """Raise ValueError with the reason when the settings cannot be used."""
    if find_restaurant(settings["restaurant"]) is None:
        raise ValueError("restaurant must be one of the names in restaurants.py, not %r" % settings["restaurant"])
    if not 1 <= settings["party_size"] <= MAX_PARTY_SIZE:
        raise ValueError("party_size must be 1 to %s" % MAX_PARTY_SIZE)
    if not 0 <= settings["dining_weekday"] <= 6:
        raise ValueError("dining_weekday must be 0 (Monday) to 6 (Sunday)")
    if settings["dining_time"] not in TIMES:
        raise ValueError("dining_time must be one of the times in the window, not %r" % settings["dining_time"])


def apply_settings(settings):
    global RESTAURANT, PARTY_SIZE, DINING_WEEKDAY, DINING_TIME
    check_settings(settings)
    RESTAURANT, PARTY_SIZE = settings["restaurant"], settings["party_size"]
    DINING_WEEKDAY, DINING_TIME = settings["dining_weekday"], settings["dining_time"]


def read_settings_file():
    """The settings saved in settings.ini, or None when there is no such file."""
    parser = configparser.ConfigParser(interpolation=None)
    if not parser.read(SETTINGS_FILE, encoding="utf-8-sig"):
        return None
    settings = current_settings()
    saved = parser["booking"] if parser.has_section("booking") else {}
    for key in settings:
        if key in saved:
            value = saved[key].strip()
            try:
                settings[key] = int(value) if key in ("party_size", "dining_weekday") else value
            except ValueError:
                raise ValueError("%s must be a number, not %r" % (key, value)) from None
    check_settings(settings)
    return settings


def write_settings_file(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        file.write("# 由視窗寫入。刪掉這個檔案就回到預設值。\n"
                   "# dining_weekday: 0 是週一，5 是週六，6 是週日。\n"
                   "[booking]\n")
        for key, value in settings.items():
            file.write("%s = %s\n" % (key, value))


# ---- Dates ----------------------------------------------------------------------

def bookable_days(today):
    """Every day the window offers on the given day, earliest first."""
    return [today + timedelta(days=offset) for offset in range(BOOKING_DAYS_AHEAD + 1)]


def next_dining_day(today, weekday=None):
    """The nearest day of the wanted weekday, today included."""
    weekday = DINING_WEEKDAY if weekday is None else weekday
    return today + timedelta(days=(weekday - today.weekday()) % 7)


def day_text(day):
    return "%s（%s）" % (day.strftime("%m/%d"), WEEKDAYS[day.weekday()])


# ---- What gets opened -------------------------------------------------------------

def maps_url(restaurant):
    """The restaurant's page on Google Maps: opening hours, address, phone."""
    return "https://www.google.com/maps?cid=%s" % restaurant["cid"]


def booking_url(restaurant, day, dining_time, party_size):
    """The page to open for this restaurant.

    Only OpenTable takes the party size, date and time in the address (tried on
    2026-12-31). inline has no such public option, so nothing is added there but the
    language; the person picks the three on the page. Phone-only restaurants get their
    Google Maps page.
    """
    channel, url = restaurant["channel"], restaurant["url"]
    if channel == PHONE:
        return maps_url(restaurant)
    if channel == INLINE:
        return url + "?language=zh-tw"
    if channel == OPENTABLE:
        return url + "?" + urlencode({"covers": party_size,
                                      "dateTime": "%sT%s" % (day.isoformat(), dining_time)})
    return url


def booking_message(day, dining_time, party_size):
    """One sentence to say on the phone or paste into a LINE chat."""
    return "您好，我想訂位：%s%s，%s 位。" % (day_text(day), dining_time, party_size)


def cheat_sheet_steps(restaurant, day, dining_time, party_size):
    """What the cheat sheet shows for this restaurant, as a list of steps.

    Each step is {"title": text, "lines": [(name, value, has_copy_button), ...], "note": text}.
    A step with no lines and no note is drawn as a heading only.
    """
    channel = restaurant["channel"]
    choices = [("人數", "%s 位" % party_size, False), ("日期", day_text(day), False), ("時間", dining_time, False)]
    message = ("訊息", booking_message(day, dining_time, party_size), True)
    phone = ("電話", restaurant["phone"], True)

    if channel == PHONE:
        return [
            {"title": "打這支電話", "lines": [phone], "note": "這家店沒有線上訂位。"},
            {"title": "照這樣講", "lines": [message], "note": ""},
            {"title": "瀏覽器打開的是 Google 地圖，可以看營業時間", "lines": [], "note": ""},
        ]
    if channel == LINE:
        return [
            {"title": "在打開的網頁加入這家店的 LINE", "lines": [], "note": ""},
            {"title": "把這段話貼給店家", "lines": [message],
             "note": "按「複製」，到 LINE 的對話框按 Ctrl + V 貼上，再自己送出。"},
            {"title": "等店家回覆才算訂到", "lines": [], "note": ""},
            {"title": "等不到回覆就打電話", "lines": [phone], "note": ""},
        ]
    if channel == OPENTABLE:
        first = {"title": "網頁已帶入這些，請核對", "lines": choices, "note": restaurant["hint"]}
    else:
        first = {"title": "在網頁上選這些", "lines": choices, "note": restaurant["hint"]}
    return [
        first,
        {"title": "填姓名、手機，照網頁指示完成驗證", "lines": [], "note": ""},
        {"title": "檢查內容，自己按送出", "lines": [], "note": ""},
        {"title": "訂不到或有問題就打電話", "lines": [phone], "note": ""},
    ]


def open_booking(restaurant, day, dining_time, party_size, show_cheat_sheet):
    """Open the page in the default browser and tell the person what to do there.

    Returns True when the person pressed 「上一步」 on the cheat sheet to choose again.
    """
    url = booking_url(restaurant, day, dining_time, party_size)
    logger.info("%s (%s, %s): %s people on %s at %s.", restaurant["name"], restaurant["area"],
                CHANNEL_NAMES[restaurant["channel"]], party_size, day.strftime("%Y/%m/%d"), dining_time)
    if restaurant["channel"] in BOOKING_PAGE_CHANNELS:
        logger.info("On the page, choose the party size, the date and the time, then send it yourself.")
    else:
        logger.info("Phone %s. Say or send: %s", restaurant["phone"], booking_message(day, dining_time, party_size))
    if webbrowser.open(url, new=2):
        logger.info("Opened in the default browser: %s", url)
    else:
        logger.error("Could not hand the page to a browser. Open it yourself: %s", url)
    if not show_cheat_sheet:
        return False
    from booking_window import show_cheat_sheet as cheat_sheet
    return cheat_sheet(restaurant, cheat_sheet_steps(restaurant, day, dining_time, party_size), maps_url(restaurant))


def print_restaurants():
    """List every restaurant, grouped by list (--list)."""
    for group in GROUPS:
        print()
        print(group)
        print()
        for restaurant in restaurants_in(group):
            print("  %s" % restaurant["name"])
            print("      %s   %s   %s" % (restaurant["area"], CHANNEL_NAMES[restaurant["channel"]],
                                          restaurant["phone"]))
            print()


def parse_arguments():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dining_date", nargs="?",
                        help="dining date as YYYY/MM/DD (default: the nearest day of the saved weekday)")
    parser.add_argument("--setup", action="store_true",
                        help="open the window first (the .exe always does)")
    parser.add_argument("--no-window", action="store_true",
                        help="(.exe only) do not open the window, use settings.ini as it is")
    parser.add_argument("--list", action="store_true",
                        help="print the restaurants and how each takes bookings, then stop")
    return parser.parse_args()


def main():
    set_up_logging()
    arguments = parse_arguments()
    if arguments.list:
        print_restaurants()
        return 0
    # The .exe is for people who do not use a terminal, so it always asks in a window.
    use_window = arguments.setup or (FROZEN and not arguments.no_window)
    try:
        saved_settings = read_settings_file()
        if saved_settings:
            apply_settings(saved_settings)
    except ValueError as error:
        if not use_window:
            logger.error("Cannot use %s: %s. Fix the file or delete it.", SETTINGS_FILE, error)
            return 1
        logger.warning("Ignoring %s: %s.", SETTINGS_FILE, error)

    today = date.today()
    days = bookable_days(today)
    if arguments.dining_date:
        try:
            dining_day = datetime.strptime(arguments.dining_date, "%Y/%m/%d").date()
        except ValueError:
            logger.error("The date must look like 2027/01/09, not %r.", arguments.dining_date)
            return 1
    else:
        dining_day = next_dining_day(today)
    # Once round for each restaurant tried: 「上一步」 on the cheat sheet comes back to the window,
    # which then shows what was chosen last time.
    while True:
        if use_window:
            from booking_window import ask_booking
            answer = ask_booking(current_settings(), [day_text(day) for day in days],
                                 days.index(dining_day) if dining_day in days else 0, TIMES, MAX_PARTY_SIZE)
            if answer is None:
                logger.info("The window was closed without starting.")
                return 0
            dining_day = days[answer["day_index"]]
            settings = {"restaurant": answer["restaurant"], "party_size": answer["party_size"],
                        "dining_weekday": dining_day.weekday(), "dining_time": answer["dining_time"]}
            apply_settings(settings)
            write_settings_file(settings)
        if dining_day not in days:
            logger.error("%s is not in the next %s days. Choose a nearer day.",
                         dining_day.strftime("%Y/%m/%d"), BOOKING_DAYS_AHEAD)
            return 1
        went_back = open_booking(find_restaurant(RESTAURANT), dining_day, DINING_TIME, PARTY_SIZE,
                                 show_cheat_sheet=use_window)
        if not went_back:
            return 0
        logger.info("Back to the window to choose again. The page already opened stays open.")


if __name__ == "__main__":
    exit_code = main()
    # Started by double-clicking the .exe, the console closes as soon as the script
    # ends. Keep it open when something went wrong, so the person can read what happened.
    if FROZEN and exit_code != 0 and sys.stdin and sys.stdin.isatty():
        print()
        input("Press Enter to close this window.")
    sys.exit(exit_code)
