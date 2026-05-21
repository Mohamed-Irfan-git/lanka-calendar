import holidays2026 from "../data/2026.json" with { type: "json" };

const holidayData = {
  2026: holidays2026
};

export function getHolidays(year) {
  return holidayData[year] || [];
}

export function getHolidayInfo(date) {
  const year = new Date(date).getFullYear();
  return getHolidays(year).find((holiday) => holiday.date === date) || null;
}

export function isHoliday(date) {
  return getHolidayInfo(date) !== null;
}

export function isWeekend(date) {
  const day = new Date(date).getDay();
  return day === 0 || day === 6;
}

export function isBusinessDay(date) {
  return !isWeekend(date) && !isHoliday(date);
}