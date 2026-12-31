/* Prints what docs/booking.js works out for every restaurant, as JSON.

   tests/test_web_page.py runs this file with Node and compares the answers with
   book_restaurant.py, so the phone page and the .exe cannot drift apart unnoticed.

   node tests/web_values.js 19:00 2 2027-01-09 2026-12-31
*/
"use strict";

const path = require("path");

const docs = path.join(__dirname, "..", "docs");
const Booking = require(path.join(docs, "booking.js"));
const data = require(path.join(docs, "restaurants.js"));

const [diningTime, partyText, ...dayTexts] = process.argv.slice(2);
const partySize = Number(partyText);

const answers = dayTexts.map(function (text) {
  const day = Booking.fromIso(text);
  return {
    day: text,
    dayText: Booking.dayText(day),
    weekday: Booking.weekday(day),
    days: Booking.bookableDays(day, data.daysAhead).map(Booking.isoDate),
    nearest: [0, 1, 2, 3, 4, 5, 6].map(function (weekday) {
      return Booking.isoDate(Booking.nextDiningDay(day, weekday));
    }),
    message: Booking.bookingMessage(day, diningTime, partySize),
    restaurants: data.restaurants.map(function (restaurant) {
      return {
        name: restaurant.name,
        bookingUrl: Booking.bookingUrl(restaurant, day, diningTime, partySize),
        mapsUrl: Booking.mapsUrl(restaurant),
        telUrl: Booking.telUrl(restaurant.phone),
        sheet: Booking.cheatSheet(restaurant, day, diningTime, partySize)
      };
    })
  };
});

// Texts that are not dates must come back as null.
const notDates = ["2027-02-30", "2027-1-9", "2027/01/09", "tomorrow", ""].map(Booking.fromIso);

process.stdout.write(JSON.stringify({ data: data, notDates: notDates, answers: answers }));
