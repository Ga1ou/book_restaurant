"""The two windows: one to pick the restaurant and the time, one cheat sheet.

book_restaurant.py opens them when the script runs as an .exe, or with --setup.
"""
import tkinter as tk
import webbrowser
from tkinter import ttk

from restaurants import CHANNEL_NAMES, GROUPS, find_restaurant, restaurants_in

PAPER, INK, MUTED, CLAY, SAND, CARD = "#F5F0E6", "#26231E", "#6B655A", "#C96442", "#EBE3D3", "#FBF8F1"
FONT = "Microsoft JhengHei UI"
TEXT, LABEL, SMALL = (FONT, 14), (FONT, 13), (FONT, 11)  # large, for people who do not like small print

EVERY_LIST = "全部"
CIRCLED = "①②③④⑤⑥"


def restaurant_summary(restaurant):
    """One line under the restaurant box: where it is, how it takes bookings, its phone."""
    return "%s　｜　%s　｜　%s" % (restaurant["area"], CHANNEL_NAMES[restaurant["channel"]], restaurant["phone"])


def ask_booking(settings, day_texts, day_index, times, max_party_size):
    """Show the window. Returns {"restaurant", "party_size", "day_index", "dining_time"}, or None when cancelled.

    settings: the values to start with, in the shape book_restaurant.current_settings() returns.
    day_texts: the days that can be chosen, as text. day_index: which one to show first.
    """
    answer = {}
    window = tk.Tk()
    window.title("一鍵訂餐廳")
    window.configure(bg=PAPER)
    window.resizable(False, False)
    ttk.Style(window).configure("TCombobox", padding=5)
    window.option_add("*TCombobox*Listbox.font", TEXT)

    # A coloured band on top, then two cards.
    band = tk.Frame(window, bg=CLAY)
    band.pack(fill="x")
    tk.Label(band, text="一鍵訂餐廳", bg=CLAY, fg=PAPER, font=(FONT, 22, "bold")).pack(
        anchor="w", padx=28, pady=(12, 0))
    tk.Label(band, text="選好按「開始」，會打開這家店的訂位頁，並給你一張小抄照著做。", bg=CLAY, fg=PAPER,
             font=SMALL).pack(anchor="w", padx=28, pady=(0, 10))

    def card(title, note):
        heading = tk.Frame(window, bg=PAPER)
        heading.pack(anchor="w", padx=28, pady=(12, 4))
        tk.Label(heading, text=title, bg=PAPER, fg=INK, font=(FONT, 15, "bold")).pack(side="left")
        tk.Label(heading, text=note, bg=PAPER, fg=MUTED, font=SMALL).pack(side="left", padx=(12, 0), pady=(4, 0))
        frame = tk.Frame(window, bg=CARD, highlightbackground=SAND, highlightthickness=2)
        frame.pack(fill="x", padx=28)
        return frame

    def label(frame, text, row, column):
        tk.Label(frame, text=text, bg=CARD, fg=INK, font=LABEL).grid(
            row=row, column=column, sticky="e", padx=(18, 8), pady=6)

    def choice(frame, values, current, row, column, width=11, span=1):
        box = ttk.Combobox(frame, values=values, state="readonly", width=width, font=TEXT)
        box.set(current)
        box.grid(row=row, column=column, columnspan=span, sticky="w", pady=6, padx=(0, 18))
        return box

    chosen = find_restaurant(settings["restaurant"]) or restaurants_in()[0]
    place = card("1　要訂哪一家", "兩份清單，共 %s 家" % len(restaurants_in()))
    label(place, "清單", 0, 0)
    group_box = choice(place, [EVERY_LIST] + GROUPS, EVERY_LIST, 0, 1)
    label(place, "餐廳", 1, 0)
    restaurant_box = choice(place, [each["name"] for each in restaurants_in()], chosen["name"], 1, 1, width=32)
    summary = tk.Label(place, text=restaurant_summary(chosen), bg=CARD, fg=MUTED, font=SMALL)
    summary.grid(row=2, column=1, sticky="w", pady=(0, 8))

    def show_group(event=None):
        """Only list the restaurants of the chosen list; keep the choice when it is still there."""
        group = None if group_box.get() == EVERY_LIST else group_box.get()
        names = [each["name"] for each in restaurants_in(group)]
        restaurant_box.configure(values=names)
        if restaurant_box.get() not in names:
            restaurant_box.set(names[0])
        show_summary()

    def show_summary(event=None):
        summary.configure(text=restaurant_summary(find_restaurant(restaurant_box.get())))

    group_box.bind("<<ComboboxSelected>>", show_group)
    restaurant_box.bind("<<ComboboxSelected>>", show_summary)

    when = card("2　幾位、什麼時候", "每家店開放訂位的天數不一樣")
    label(when, "人數", 0, 0)
    party_box = choice(when, ["%s 位" % count for count in range(1, max_party_size + 1)],
                       "%s 位" % settings["party_size"], 0, 1)
    label(when, "時間", 0, 2)
    time_box = choice(when, times, settings["dining_time"], 0, 3)
    label(when, "日期", 1, 0)
    day_box = choice(when, day_texts, day_texts[day_index], 1, 1)

    tk.Label(window, bg=SAND, fg=INK, font=SMALL, justify="left", anchor="w", padx=14, pady=8,
             text="按「開始」後，瀏覽器會打開訂位頁，旁邊出現一張小抄。\n"
                  "只能打電話的店，小抄上會有電話和一句可以照著講的話。").pack(fill="x", padx=28, pady=(12, 0))

    def start():
        answer["restaurant"] = restaurant_box.get()
        answer["party_size"] = party_box.current() + 1
        answer["day_index"] = day_box.current()
        answer["dining_time"] = time_box.get()
        window.destroy()

    buttons = tk.Frame(window, bg=PAPER)
    buttons.pack(anchor="e", padx=28, pady=(12, 16))
    tk.Button(buttons, text="取消", command=window.destroy, font=TEXT, bg=SAND, fg=INK, relief="flat",
              activebackground=SAND, padx=22, pady=6, cursor="hand2").pack(side="left", padx=(0, 12))
    tk.Button(buttons, text="開始", command=start, font=(FONT, 14, "bold"), bg=CLAY, fg=PAPER, relief="flat",
              activebackground=INK, activeforeground=PAPER, padx=34, pady=6, cursor="hand2").pack(side="left")
    window.bind("<Return>", lambda event: start())
    window.bind("<Escape>", lambda event: window.destroy())

    # Open in the middle of the screen, in front of the other windows.
    window.update_idletasks()
    window.geometry("+%d+%d" % ((window.winfo_screenwidth() - window.winfo_width()) // 2,
                                max(20, (window.winfo_screenheight() - window.winfo_height()) // 4)))
    window.lift()
    window.attributes("-topmost", True)
    window.after(300, lambda: window.attributes("-topmost", False))
    window.mainloop()
    return answer or None


def show_cheat_sheet(restaurant, steps, map_url):
    """A small window that stays on top of the browser: what to do, and copy buttons.

    steps: what book_restaurant.cheat_sheet_steps() returns. map_url: the restaurant on Google Maps.
    Returns True when the person pressed 「上一步」 to choose again, False when they closed the sheet.
    """
    answer = {"back": False}
    window = tk.Tk()
    window.title("訂位小抄")
    window.configure(bg=PAPER)
    window.resizable(False, False)

    band = tk.Frame(window, bg=CLAY)
    band.pack(fill="x")
    tk.Label(band, text="訂位小抄", bg=CLAY, fg=PAPER, font=(FONT, 17, "bold")).pack(anchor="w", padx=22, pady=(8, 0))
    tk.Label(band, text="%s　｜　%s" % (restaurant["name"], CHANNEL_NAMES[restaurant["channel"]]), bg=CLAY, fg=PAPER,
             font=SMALL, wraplength=400, justify="left").pack(anchor="w", padx=22, pady=(0, 8))

    def line(frame, name, value, row, copy):
        # A sentence is shown smaller and on two lines; the copy button still copies it as one line.
        long_value = len(value) > 14
        shown = value.replace("：", "：\n", 1) if long_value else value
        tk.Label(frame, text=name, bg=CARD, fg=MUTED, font=LABEL).grid(row=row, column=0, sticky="e", padx=(14, 8), pady=2)
        tk.Label(frame, text=shown, bg=CARD, fg=INK, font=(FONT, 12 if long_value else 15, "bold"), justify="left",
                 wraplength=250).grid(row=row, column=1, sticky="w", padx=(0, 14), pady=2)
        if copy:
            button = tk.Button(frame, text="複製", font=LABEL, bg=SAND, fg=INK, relief="flat", activebackground=CLAY,
                               activeforeground=PAPER, padx=14, pady=0, cursor="hand2")

            def copy_value():
                window.clipboard_clear()
                window.clipboard_append(value)
                window.update()  # keeps the text on the clipboard
                button.configure(text="已複製", bg=CLAY, fg=PAPER)
                window.after(1500, lambda: button.configure(text="複製", bg=SAND, fg=INK))

            button.configure(command=copy_value)
            button.grid(row=row, column=2, padx=(0, 14), pady=3)

    for number, step in zip(CIRCLED, steps):
        tk.Label(window, text="%s　%s" % (number, step["title"]), bg=PAPER, fg=INK, font=(FONT, 13, "bold"),
                 wraplength=420, justify="left").pack(anchor="w", padx=22, pady=(7, 2))
        if not step["lines"] and not step["note"]:
            continue
        frame = tk.Frame(window, bg=CARD, highlightbackground=SAND, highlightthickness=2)
        frame.pack(fill="x", padx=22)
        for row, (name, value, copy) in enumerate(step["lines"]):
            line(frame, name, value, row, copy)
        if step["note"]:
            tk.Label(frame, text=step["note"], bg=CARD, fg=INK, font=SMALL, justify="left", wraplength=400).grid(
                row=len(step["lines"]), column=0, columnspan=3, sticky="w", padx=14, pady=4)

    def go_back():
        answer["back"] = True
        window.destroy()

    # 「上一步」 sits on the left, where people look for the way back; the main button stays on the right.
    buttons = tk.Frame(window, bg=PAPER)
    buttons.pack(fill="x", padx=22, pady=(10, 14))
    tk.Button(buttons, text="上一步", command=go_back, font=LABEL, bg=SAND, fg=INK, relief="flat",
              activebackground=SAND, padx=14, pady=5, cursor="hand2").pack(side="left")
    tk.Button(buttons, text="訂好了，關閉小抄", command=window.destroy, font=TEXT, bg=CLAY, fg=PAPER, relief="flat",
              activebackground=INK, activeforeground=PAPER, padx=18, pady=5, cursor="hand2").pack(side="right")
    tk.Button(buttons, text="看 Google 地圖", command=lambda: webbrowser.open(map_url, new=2), font=LABEL,
              bg=SAND, fg=INK, relief="flat", activebackground=SAND, padx=14, pady=5, cursor="hand2").pack(
        side="right", padx=10)

    # Sit at the right edge of the screen, on top of the browser.
    window.update_idletasks()
    window.geometry("+%d+%d" % (window.winfo_screenwidth() - window.winfo_width() - 30, 20))
    window.attributes("-topmost", True)
    window.mainloop()
    return answer["back"]
