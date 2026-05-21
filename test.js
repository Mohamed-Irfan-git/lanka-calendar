import { getAvailableYears } from "./src/core/holidays.js";
import {
  getHolidays,
  getHolidaysByDate,
  getHolidayInfo,
  isHoliday,
  isPublicHoliday,
  isBankHoliday,
  isMercantileHoliday,
  isPoyaDay,
  isWeekend,
  isBusinessDay,
  createCalendarMonth,
  createCalendarYear
} from "./src/index.js";

console.log("All holidays 2026:");
console.log(getHolidays(2026));

console.log("Holidays on 2026-05-01:");
console.log(getHolidaysByDate("2026-05-01"));

console.log("First holiday info:");
console.log(getHolidayInfo("2026-05-01"));

console.log("Is holiday:", isHoliday("2026-02-04"));
console.log("Is public holiday:", isPublicHoliday("2026-02-04"));
console.log("Is bank holiday:", isBankHoliday("2026-02-04"));
console.log("Is mercantile holiday:", isMercantileHoliday("2026-02-04"));
console.log("Is Poya day:", isPoyaDay("2026-05-01"));
console.log("Is weekend:", isWeekend("2026-05-02"));
console.log("Is business day:", isBusinessDay("2026-02-04"));

console.log("May 2026 calendar:");
console.log(createCalendarMonth(2026, 5));

console.log("Full 2025 calendar:");
const year = createCalendarYear(2025);
const getYears = getAvailableYears();
console.log(getYears);

