import holidays2019 from "../data/2019.json" with { type: "json" };
import holidays2020 from "../data/2020.json" with { type: "json" };
import holidays2021 from "../data/2021.json" with { type: "json" };
import holidays2022 from "../data/2022.json" with { type: "json" };
import holidays2023 from "../data/2023.json" with { type: "json" };
import holidays2024 from "../data/2024.json" with { type: "json" };
import holidays2025 from "../data/2025.json" with { type: "json" };
import holidays2026 from "../data/2026.json" with { type: "json" };

const holidayData = {
  2019: holidays2019,
  2020: holidays2020,
  2021: holidays2021,
  2022: holidays2022,
  2023: holidays2023,
  2024: holidays2024,
  2025: holidays2025,
  2026: holidays2026
};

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