/* What the phone page works out: which days can be chosen, which page to open and what the
   cheat sheet says. Nothing here touches the page itself, so tests/web_values.js can run this
   file with Node and tests/test_web_page.py can compare the answers with book_restaurant.py. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.Booking = factory();
  }
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  var WEEKDAYS = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"];  // Monday is 0, as in Python

  function pad(number) {
    return (number < 10 ? "0" : "") + number;
  }

  // ---- Dates -------------------------------------------------------------------
  // A day is a Date at noon, local time, so adding days never lands on the day before.

  function makeDay(year, month, dayOfMonth) {
    return new Date(year, month - 1, dayOfMonth, 12);
  }

  function today() {
    var now = new Date();
    return makeDay(now.getFullYear(), now.getMonth() + 1, now.getDate());
  }

  function isoDate(day) {
    return day.getFullYear() + "-" + pad(day.getMonth() + 1) + "-" + pad(day.getDate());
  }

  /* The day written as 2027-01-09, or null when the text is not a real date. */
  function fromIso(text) {
    var parts = /^(\d{4})-(\d{2})-(\d{2})$/.exec(text || "");
    if (!parts) {
      return null;
    }
    var day = makeDay(Number(parts[1]), Number(parts[2]), Number(parts[3]));
    return isoDate(day) === text ? day : null;
  }

  function addDays(day, count) {
    return makeDay(day.getFullYear(), day.getMonth() + 1, day.getDate() + count);
  }

  function weekday(day) {
    return (day.getDay() + 6) % 7;
  }

  /* Every day the page offers on the given day, earliest first. */
  function bookableDays(first, daysAhead) {
    var days = [];
    for (var offset = 0; offset <= daysAhead; offset += 1) {
      days.push(addDays(first, offset));
    }
    return days;
  }

  /* The nearest day of the wanted weekday, the given day included. */
  function nextDiningDay(first, wantedWeekday) {
    return addDays(first, (wantedWeekday - weekday(first) + 7) % 7);
  }

  function dayText(day) {
    return pad(day.getMonth() + 1) + "/" + pad(day.getDate()) + "（" + WEEKDAYS[weekday(day)] + "）";
  }

  // ---- What gets opened ----------------------------------------------------------

  /* The restaurant's page on Google Maps: opening hours, address, phone. */
  function mapsUrl(restaurant) {
    return "https://www.google.com/maps?cid=" + restaurant.cid;
  }

  /* The booking page of this restaurant, or "" when it only takes phone calls.
     Only OpenTable takes the party size, date and time in the address; inline gets the
     language and nothing else. The same rules as booking_url() in book_restaurant.py. */
  function bookingUrl(restaurant, day, diningTime, partySize) {
    if (restaurant.channel === "phone") {
      return "";
    }
    if (restaurant.channel === "inline") {
      return restaurant.url + "?language=zh-tw";
    }
    if (restaurant.channel === "opentable") {
      return restaurant.url + "?covers=" + partySize +
        "&dateTime=" + encodeURIComponent(isoDate(day) + "T" + diningTime);
    }
    return restaurant.url;
  }

  /* The link that makes a phone dial this number. */
  function telUrl(phone) {
    return "tel:" + phone.replace(/[^0-9+]/g, "");
  }

  /* One sentence to say on the phone or paste into a LINE chat. */
  function bookingMessage(day, diningTime, partySize) {
    return "您好，我想訂位：" + dayText(day) + diningTime + "，" + partySize + " 位。";
  }

  // ---- The cheat sheet -----------------------------------------------------------

  /* What the cheat sheet shows for this restaurant.

     Returns {action, steps}. action is the big button at the bottom: {kind, label, href},
     kind being "page", "line" or "call". Each step is {title, lines, note}; each line is
     {name, value, copy, call}: copy says whether it gets a copy button, call is a tel: link
     or "". */
  function cheatSheet(restaurant, day, diningTime, partySize) {
    function line(name, value, copy, call) {
      return { name: name, value: value, copy: copy, call: call || "" };
    }
    function step(title, lines, note) {
      return { title: title, lines: lines || [], note: note || "" };
    }

    var channel = restaurant.channel;
    var call = telUrl(restaurant.phone);
    var phone = line("電話", restaurant.phone, false, call);
    var message = line("訊息", bookingMessage(day, diningTime, partySize), true);

    if (channel === "phone") {
      return {
        action: { kind: "call", label: "撥電話 " + restaurant.phone, href: call },
        steps: [
          step("按最下面的「撥電話」", [phone], "這家店沒有線上訂位。"),
          step("照這樣講", [message]),
          step("想先看營業時間，按「看 Google 地圖」")
        ]
      };
    }
    if (channel === "line") {
      return {
        action: { kind: "line", label: "打開 LINE", href: bookingUrl(restaurant, day, diningTime, partySize) },
        steps: [
          step("先複製這段話", [message]),
          step("按最下面的「打開 LINE」，加入這家店"),
          step("在對話框長按，選「貼上」，自己送出", [], "等店家回覆才算訂到。"),
          step("等不到回覆就打電話", [phone])
        ]
      };
    }
    var choices = [
      line("人數", partySize + " 位", false),
      line("日期", dayText(day), false),
      line("時間", diningTime, false)
    ];
    var first = channel === "opentable" ? "訂位頁會先帶入這些，請核對" : "到訂位頁要選這些";
    return {
      action: { kind: "page", label: "打開訂位頁", href: bookingUrl(restaurant, day, diningTime, partySize) },
      steps: [
        step(first, choices, restaurant.hint),
        step("按最下面的「打開訂位頁」", [], "訂位頁會開在新的分頁。要再看小抄，切回這一頁。"),
        step("填姓名、手機，照網頁指示完成驗證"),
        step("檢查內容，自己按送出"),
        step("訂不到或有問題就打電話", [phone])
      ]
    };
  }

  return {
    WEEKDAYS: WEEKDAYS,
    today: today,
    isoDate: isoDate,
    fromIso: fromIso,
    addDays: addDays,
    weekday: weekday,
    bookableDays: bookableDays,
    nextDiningDay: nextDiningDay,
    dayText: dayText,
    mapsUrl: mapsUrl,
    bookingUrl: bookingUrl,
    telUrl: telUrl,
    bookingMessage: bookingMessage,
    cheatSheet: cheatSheet
  };
});
