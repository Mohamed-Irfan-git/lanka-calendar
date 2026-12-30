import holidayData from "../data/index.js";

export function getHolidays(year) {
  return holidayData[year] || [];
}

export function getHolidaysByDate(date) {
  const year = new Date(date).getFullYear();

  return getHolidays(year).filter((holiday) => holiday.date === date);
}

export function getHolidayInfo(date) {
  const holidays = getHolidaysByDate(date);

  return holidays.length > 0 ? holidays[0] : null;
}

export function isHoliday(date) {
  return getHolidaysByDate(date).length > 0;
}

export function isPublicHoliday(date) {
  return getHolidaysByDate(date).some((holiday) => holiday.is_public_holiday);
}

export function isBankHoliday(date) {
  return getHolidaysByDate(date).some((holiday) => holiday.is_bank_holiday);
}

export function isMercantileHoliday(date) {
  return getHolidaysByDate(date).some((holiday) => holiday.is_mercantile_holiday);
}

export function isPoyaDay(date) {
  return getHolidaysByDate(date).some((holiday) => holiday.is_poya);
}

export function isWeekend(date) {
  const day = new Date(date).getDay();
  return day === 0 || day === 6;
}

export function isBusinessDay(date) {
  return !isWeekend(date) && !isPublicHoliday(date) && !isBankHoliday(date);
}
export function getAvailableYears() {
  return Object.keys(holidayData).map(Number).sort((a, b) => a - b);
}
