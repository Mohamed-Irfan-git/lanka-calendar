import {
  getHolidayInfo,
  isHoliday,
  isWeekend,
  isBusinessDay
} from "./holidays.js";

function formatDate(year, month, day) {
  return `${year}-${String(month).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
}

export function createCalendarMonth(year, month) {
  const days = [];
  const totalDays = new Date(year, month, 0).getDate();
  const today = new Date().toISOString().split("T")[0];

  for (let day = 1; day <= totalDays; day++) {
    const date = formatDate(year, month, day);
    const jsDate = new Date(date);

    days.push({
      date,
      year,
      month,
      day,
      dayName: jsDate.toLocaleDateString("en-US", { weekday: "long" }),
      isToday: date === today,
      isWeekend: isWeekend(date),
      isHoliday: isHoliday(date),
      isBusinessDay: isBusinessDay(date),
      holiday: getHolidayInfo(date)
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