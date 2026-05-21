import {
  getHolidaysByDate,
  isHoliday,
  isWeekend,
  isBusinessDay,
  isPublicHoliday,
  isBankHoliday,
  isMercantileHoliday,
  isPoyaDay
} from "./holidays.js";


function getLocalDateString(date = new Date()) {
  return (
    date.getFullYear() +
    "-" +
    String(date.getMonth() + 1).padStart(2, "0") +
    "-" +
    String(date.getDate()).padStart(2, "0")
  );
}

function formatDate(year, month, day) {
  return (
    year +
    "-" +
    String(month).padStart(2, "0") +
    "-" +
    String(day).padStart(2, "0")
  );
}

export function createCalendarMonth(year, month) {
  const days = [];
  const totalDays = new Date(year, month, 0).getDate();

  const today = getLocalDateString();

  for (let day = 1; day <= totalDays; day++) {
    const date = formatDate(year, month, day);

    const jsDate = new Date(year, month - 1, day);

    const holidays = getHolidaysByDate(date);

    days.push({
      date,
      year,
      month,
      day,

      dayName: jsDate.toLocaleDateString(
        "en-US",
        { weekday: "long" }
      ),

      isToday: date === today,

      isWeekend: isWeekend(date),
      isHoliday: isHoliday(date),
      isPublicHoliday: isPublicHoliday(date),
      isBankHoliday: isBankHoliday(date),
      isMercantileHoliday: isMercantileHoliday(date),
      isPoyaDay: isPoyaDay(date),
      isBusinessDay: isBusinessDay(date),

      holidays,

      holiday: holidays[0] || null
    });
  }

  return days;
}

export function createCalendarYear(year) {
  const months = [];

  for (let month = 1; month <= 12; month++) {
    months.push({
      year,
      month,
      days: createCalendarMonth(year, month)
    });
  }

  return months;
}