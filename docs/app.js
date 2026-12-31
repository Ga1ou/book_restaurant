/* The phone page: fills the two screens and remembers the last choice on this phone.
   What to open and what the cheat sheet says comes from booking.js; the restaurants come
   from restaurants.js. Nothing is sent anywhere: the page only shows links for the person to tap. */
(function () {
  "use strict";

  var data = self.BOOKING_DATA;
  var Booking = self.Booking;

  var CHOICE_KEY = "book_restaurant.choice";  // localStorage: restaurant, party size, weekday, time
  var DAY_KEY = "book_restaurant.day";        // sessionStorage: the exact day, for this visit only
  var SHEET = "#sheet";                       // the address ends with this while the cheat sheet shows
  var CIRCLED = "①②③④⑤⑥";
  var EVERY_LIST = "全部";
  var LONG_VALUE = 14;                        // longer values are shown in smaller letters

  function byId(id) {
    return document.getElementById(id);
  }

  var formView = byId("form-view");
  var sheetView = byId("sheet-view");
  var groupButtons = byId("groups");
  var restaurantBox = byId("restaurant");
  var summary = byId("summary");
  var partyBox = byId("party");
  var dayBox = byId("day");
  var timeBox = byId("time");
  var steps = byId("steps");
  var action = byId("action");
  var said = byId("said");

  var group = null;          // the list being shown; null means every list
  var firstDay = null;       // the first day in the date box, to notice when midnight has passed
  var cameFromForm = false;  // whether "back" can simply go one page back

  function element(tag, className, text) {
    var made = document.createElement(tag);
    if (className) {
      made.className = className;
    }
    if (text !== undefined) {
      made.textContent = text;
    }
    return made;
  }

  function option(value, text) {
    var made = element("option", "", text);
    made.value = value;
    return made;
  }

  function findRestaurant(name) {
    for (var index = 0; index < data.restaurants.length; index += 1) {
      if (data.restaurants[index].name === name) {
        return data.restaurants[index];
      }
    }
    return null;
  }

  // ---- What the phone remembers ----------------------------------------------------
  // A browser in private mode may refuse to store anything; the page then starts from
  // the defaults each time.

  function readStored(storageName, key) {
    try {
      return window[storageName].getItem(key);
    } catch (error) {
      return null;
    }
  }

  function store(storageName, key, value) {
    try {
      window[storageName].setItem(key, value);
    } catch (error) {
      // Nothing to do: the choice is just not remembered.
    }
  }

  function isWholeNumber(value, lowest, highest) {
    return typeof value === "number" && Math.floor(value) === value && value >= lowest && value <= highest;
  }

  /* The last choice on this phone; anything missing or no longer valid falls back to the default. */
  function savedChoice() {
    var choice = {
      restaurant: data.defaults.restaurant,
      partySize: data.defaults.partySize,
      weekday: data.defaults.weekday,
      time: data.defaults.time
    };
    var saved = null;
    try {
      saved = JSON.parse(readStored("localStorage", CHOICE_KEY) || "null");
    } catch (error) {
      saved = null;
    }
    if (saved && typeof saved === "object") {
      if (findRestaurant(saved.restaurant)) {
        choice.restaurant = saved.restaurant;
      }
      if (isWholeNumber(saved.partySize, 1, data.maxPartySize)) {
        choice.partySize = saved.partySize;
      }
      if (isWholeNumber(saved.weekday, 0, 6)) {
        choice.weekday = saved.weekday;
      }
      if (data.times.indexOf(saved.time) !== -1) {
        choice.time = saved.time;
      }
    }
    return choice;
  }

  function remember() {
    var day = Booking.fromIso(dayBox.value);
    store("localStorage", CHOICE_KEY, JSON.stringify({
      restaurant: restaurantBox.value,
      partySize: Number(partyBox.value),
      weekday: Booking.weekday(day),
      time: timeBox.value
    }));
    store("sessionStorage", DAY_KEY, dayBox.value);
  }

  // ---- Screen 1: the choices --------------------------------------------------------

  function showGroups() {
    groupButtons.textContent = "";
    [null].concat(data.groups).forEach(function (each) {
      var button = element("button", "", each === null ? EVERY_LIST : each);
      button.type = "button";
      button.setAttribute("aria-pressed", String(each === group));
      button.addEventListener("click", function () {
        group = each;
        showGroups();
        showRestaurants(restaurantBox.value);
      });
      groupButtons.appendChild(button);
    });
  }

  /* List the restaurants of the chosen list; keep the choice when it is still there. */
  function showRestaurants(wanted) {
    var names = [];
    restaurantBox.textContent = "";
    data.groups.forEach(function (each) {
      if (group !== null && group !== each) {
        return;
      }
      // With every list shown, each list gets its own heading inside the box.
      var parent = restaurantBox;
      if (group === null) {
        parent = element("optgroup");
        parent.label = each;
        restaurantBox.appendChild(parent);
      }
      data.restaurants.forEach(function (restaurant) {
        if (restaurant.group === each) {
          parent.appendChild(option(restaurant.name, restaurant.name));
          names.push(restaurant.name);
        }
      });
    });
    restaurantBox.value = names.indexOf(wanted) !== -1 ? wanted : names[0];
    showSummary();
  }

  /* Under the restaurant box: where it is, how it takes bookings, its phone. */
  function showSummary() {
    var restaurant = findRestaurant(restaurantBox.value);
    summary.textContent = "";
    [restaurant.area, data.channelNames[restaurant.channel], restaurant.phone].forEach(function (text) {
      summary.appendChild(element("li", "", text));
    });
  }

  /* Fill the date box from today on. Keeps the chosen day when it can still be chosen. */
  function showDays(wantedIso, weekday) {
    var first = Booking.today();
    var days = Booking.bookableDays(first, data.daysAhead);
    var values = days.map(Booking.isoDate);
    firstDay = values[0];
    dayBox.textContent = "";
    days.forEach(function (day, index) {
      dayBox.appendChild(option(values[index], Booking.dayText(day)));
    });
    dayBox.value = values.indexOf(wantedIso) !== -1 ? wantedIso
      : Booking.isoDate(Booking.nextDiningDay(first, weekday));
  }

  /* A page left open overnight still lists yesterday: fill the date box again. */
  function refreshDays() {
    if (firstDay !== Booking.isoDate(Booking.today())) {
      showDays(dayBox.value, Booking.weekday(Booking.fromIso(dayBox.value)));
    }
  }

  function showForm() {
    var choice = savedChoice();
    var count;
    byId("count").textContent = data.groups.length + " 份清單，共 " + data.restaurants.length + " 家";
    showGroups();
    showRestaurants(choice.restaurant);
    for (count = 1; count <= data.maxPartySize; count += 1) {
      partyBox.appendChild(option(String(count), count + " 位"));
    }
    partyBox.value = String(choice.partySize);
    data.times.forEach(function (time) {
      timeBox.appendChild(option(time, time));
    });
    timeBox.value = choice.time;
    showDays(readStored("sessionStorage", DAY_KEY), choice.weekday);
  }

  // ---- Screen 2: the cheat sheet -------------------------------------------------------

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      // Some browsers have the new way but refuse it; try the old way before giving up.
      return navigator.clipboard.writeText(text).catch(function () {
        return copyTextTheOldWay(text);
      });
    }
    return copyTextTheOldWay(text);
  }

  /* For older browsers, and for pages not served over https. */
  function copyTextTheOldWay(text) {
    return new Promise(function (resolve, reject) {
      var area = element("textarea", "quiet");
      area.value = text;
      area.setAttribute("readonly", "");
      document.body.appendChild(area);
      area.select();
      var copied = false;
      try {
        copied = document.execCommand("copy");
      } catch (error) {
        copied = false;
      }
      document.body.removeChild(area);
      if (copied) {
        resolve();
      } else {
        reject(new Error("copy refused"));
      }
    });
  }

  function copyButton(text, shown) {
    var button = element("button", "small-button", "複製");
    button.type = "button";
    button.addEventListener("click", function () {
      copyText(text).then(function () {
        button.textContent = "已複製";
        button.classList.add("done");
        said.textContent = "已複製：" + text;
        window.setTimeout(function () {
          button.textContent = "複製";
          button.classList.remove("done");
        }, 1500);
      }, function () {
        // The browser would not copy: select the text so the person can copy it by hand.
        var range = document.createRange();
        range.selectNodeContents(shown);
        var selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        button.textContent = "已選取";
        said.textContent = "沒辦法自動複製，文字已選取，請長按選「複製」。";
        window.setTimeout(function () {
          button.textContent = "複製";
        }, 4000);
      });
    });
    return button;
  }

  function showLine(parent, line) {
    var value = element("span", line.value.length > LONG_VALUE ? "value long" : "value", line.value);
    parent.appendChild(element("span", "name", line.name));
    parent.appendChild(value);
    if (line.copy) {
      parent.appendChild(copyButton(line.value, value));
    } else if (line.call) {
      var call = element("a", "small-button", "撥號");
      call.href = line.call;
      call.setAttribute("aria-label", "撥號 " + line.value);
      parent.appendChild(call);
    } else {
      parent.appendChild(element("span"));
    }
  }

  function showSheet() {
    var restaurant = findRestaurant(restaurantBox.value);
    var sheet = Booking.cheatSheet(restaurant, Booking.fromIso(dayBox.value), timeBox.value, Number(partyBox.value));

    // The name on one line, how the restaurant takes bookings on the next: long names stay tidy.
    var heading = byId("sheet-title");
    heading.textContent = "";
    heading.appendChild(element("strong", "", restaurant.name));
    heading.appendChild(element("span", "", data.channelNames[restaurant.channel]));
    steps.textContent = "";
    sheet.steps.forEach(function (step, index) {
      var title = element("h2", "step");
      title.appendChild(element("span", "", CIRCLED.charAt(index)));
      title.appendChild(element("span", "", step.title));
      steps.appendChild(title);
      if (!step.lines.length && !step.note) {
        return;
      }
      var card = element("section", "card");
      if (step.lines.length) {
        var lines = element("div", "lines");
        step.lines.forEach(function (line) {
          showLine(lines, line);
        });
        card.appendChild(lines);
      }
      if (step.note) {
        card.appendChild(element("p", "note", step.note));
      }
      steps.appendChild(card);
    });

    action.textContent = sheet.action.label;
    action.href = sheet.action.href;
    if (sheet.action.kind === "call") {
      // Dialling stays on this page; a booking page opens in a new tab so the sheet stays here.
      action.removeAttribute("target");
      action.removeAttribute("rel");
    } else {
      action.target = "_blank";
      action.rel = "noopener noreferrer";
    }
    byId("map").href = Booking.mapsUrl(restaurant);
  }

  // ---- Which screen shows -------------------------------------------------------------
  // The cheat sheet has its own address (…#sheet), so the phone's back button returns to
  // the choices, and reloading the page keeps the sheet.

  function showScreen() {
    var onSheet = location.hash === SHEET;
    if (onSheet) {
      showSheet();
    }
    formView.hidden = onSheet;
    sheetView.hidden = !onSheet;
    document.title = onSheet ? "訂位小抄｜一鍵訂餐廳" : "一鍵訂餐廳";
    window.scrollTo(0, 0);
    (onSheet ? sheetView : formView).querySelector("h1").focus({ preventScroll: true });
  }

  restaurantBox.addEventListener("change", showSummary);

  byId("next").addEventListener("click", function () {
    refreshDays();
    remember();
    cameFromForm = true;
    location.hash = SHEET;
  });

  byId("back").addEventListener("click", function () {
    if (cameFromForm) {
      history.back();
    } else {
      // The page was opened straight on the sheet: there is no earlier page to go back to.
      history.replaceState(null, "", location.pathname + location.search);
      showScreen();
    }
  });

  window.addEventListener("hashchange", showScreen);
  document.addEventListener("visibilitychange", function () {
    if (!document.hidden && location.hash !== SHEET) {
      refreshDays();
    }
  });

  showForm();
  showScreen();
})();
