import {
  getHolidays,
  isHoliday,
  isBusinessDay,
  createCalendarMonth
} from "./src/index.js";

console.log(getHolidays(2026));
console.log(isHoliday("2026-02-04"));
console.log(isBusinessDay("2026-02-04"));
console.log(createCalendarMonth(2026, 5));