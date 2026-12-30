import requests
import json
import re
import sys
from bs4 import BeautifulSoup
from pathlib import Path
from datetime import datetime, date

MONTHS = {
    "January": "01", "February": "02", "March": "03",
    "April": "04", "May": "05", "June": "06",
    "July": "07", "August": "08", "September": "09",
    "October": "10", "November": "11", "December": "12"
}

POYA_NAMES = [
    "Duruthu", "Navam", "Madin", "Bak", "Vesak", "Poson",
    "Esala", "Nikini", "Binara", "Vap", "Ill", "Unduwap"
]

def slugify(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-")

def normalize_name(name):
    name = " ".join(name.split())

    fixes = {
        "Tamil Thai": "Tamil Thai Pongal Day",
        "Milad-Un-Nabi (Holy": "Milad-Un-Nabi (Holy Prophet's Birthday)",
        "Id-Ul-Allah (Hadji Festival Day)": "Id-Ul-Alha (Hadji Festival Day)",
        "Day": "Day Prior to Sinhala & Tamil New Year Day"
    }

    if name in fixes:
        return fixes[name]

    for poya in POYA_NAMES:
        if re.fullmatch(rf"{poya}\s+Full(\s+Moon)?", name, re.IGNORECASE):
            return f"{poya} Full Moon Poya Day"

    if name == "Day following Vesak Full":
        return "Day Following Vesak Full Moon Poya Day"

    return name

def detect_category_and_religion(name):
    lower = name.lower()

    if "poya" in lower or "vesak" in lower or "poson" in lower:
        return "religious", "Buddhism"

    if "id-ul" in lower or "milad" in lower or "ramazan" in lower or "hadji" in lower:
        return "religious", "Islam"

    if "deepawali" in lower or "mahasivarathri" in lower or "thai pongal" in lower:
        return "religious", "Hinduism"

    if "christmas" in lower or "good friday" in lower:
        return "religious", "Christianity"

    if "independence" in lower:
        return "national", None

    if "may day" in lower or "workers" in lower:
        return "international", None

    if "new year" in lower:
        return "cultural", None

    return "general", None

def parse_types(codes):
    clean_codes = codes.replace(".", "").replace(",", " ").upper()
    types = []

    if "B" in clean_codes:
        types.append("Bank")
    if "P" in clean_codes:
        types.append("Public")
    if "M" in clean_codes:
        types.append("Mercantile")

    return list(dict.fromkeys(types))

def create_holiday_object(year, month_name, day, raw_name, codes, source_url):
    name = normalize_name(raw_name)
    month = int(MONTHS[month_name])
    day = int(day)
    holiday_date = date(year, month, day)

    types = parse_types(codes)

    category, religion = detect_category_and_religion(name)

    is_poya = "poya" in name.lower()

    flexible_date_keywords = ["id-ul", "milad", "ramazan", "hadji"]
    may_change = any(word in name.lower() for word in flexible_date_keywords)

    return {
        "id": f"{year}-{slugify(name)}",
        "name": name,
        "date": holiday_date.isoformat(),
        "year": year,
        "month": month,
        "day": day,
        "day_name": holiday_date.strftime("%A"),

        "type": types,
        "category": category,
        "religion": religion,

        "is_poya": is_poya,
        "is_public_holiday": "Public" in types,
        "is_bank_holiday": "Bank" in types,
        "is_mercantile_holiday": "Mercantile" in types,

        "status": "confirmed",
        "is_tentative": False,
        "may_change": may_change,

        "names": {
            "en": name,
            "si": None,
            "ta": None
        },

        "source": {
            "name": "Central Bank of Sri Lanka",
            "url": source_url
        },

        "last_updated": datetime.now().date().isoformat()
    }

def get_cbsl_url(year):
    return f"https://www.cbsl.gov.lk/en/about/about-the-bank/bank-holidays-{year}"

def fetch_cbsl_page(year):
    url = get_cbsl_url(year)

    try:
        response = requests.get(
            url,
            timeout=20,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (compatible; lanka-calendar-holiday-updater/1.0; "
                    "+https://github.com/Mohamed-Irfan-git/lanka-calendar)"
                )
            },
        )

        if response.status_code == 404:
            print(f"Skipped {year}: CBSL holiday page not available.")
            return None, url

        response.raise_for_status()
        return response.text, url

    except requests.RequestException as error:
        print(f"Skipped {year}: request failed - {error}")
        return None, url

def extract_date_parts(date_text):
    date_text = " ".join(date_text.split())
    month_pattern = "|".join(MONTHS)

    match = re.search(
        rf"\b(?:(?P<month_first>{month_pattern})\s+(?P<day_first>\d{{1,2}})|"
        rf"(?P<day_second>\d{{1,2}})\s+(?P<month_second>{month_pattern}))\b",
        date_text,
        re.IGNORECASE,
    )

    if not match:
        return None, None

    month_name = match.group("month_first") or match.group("month_second")
    day = match.group("day_first") or match.group("day_second")
    return month_name.title(), day

def parse_cbsl_tables(soup, year, url):
    holidays = []

    for table in soup.find_all("table"):
        rows = table.find_all("tr")

        for row in rows:
            cells = [cell.get_text(" ", strip=True) for cell in row.find_all(["td", "th"])]

            if len(cells) < 3:
                continue

            row_text = " ".join(cells)

            month_name, day = extract_date_parts(row_text)

            if not month_name or not day:
                continue

            codes = ""
            for cell in reversed(cells):
                if re.fullmatch(r"[BPM\.\s,]+", cell.upper()):
                    codes = cell
                    break

            if not codes:
                code_match = re.search(r"\b(B\.?\s*P\.?\s*M?\.?|B\.?\s*P\.?|P\.?\s*M?\.?|B\.?|P\.?|M\.?)\b", row_text)
                codes = code_match.group(1) if code_match else ""

            possible_name_cells = []

            for cell in cells:
                if extract_date_parts(cell)[0]:
                    continue
                if re.fullmatch(r"[BPM\.\s,]+", cell.upper()):
                    continue
                if cell.lower() in ["date", "day", "description", "holiday", "type"]:
                    continue

                possible_name_cells.append(cell)

            if not possible_name_cells:
                continue

            raw_name = max(possible_name_cells, key=len)

            holiday = create_holiday_object(
                year=year,
                month_name=month_name,
                day=day,
                raw_name=raw_name,
                codes=codes,
                source_url=url
            )

            holidays.append(holiday)

    return holidays

def parse_cbsl_text_fallback(soup, year, url):
    text = soup.get_text("\n")
    holidays = []
    month_pattern = "|".join(MONTHS)

    pattern = re.compile(
        rf"\b(?:(?P<month_first>{month_pattern})\s+(?P<day_first>\d{{1,2}})|"
        rf"(?P<day_second>\d{{1,2}})\s+(?P<month_second>{month_pattern}))"
        rf",?\s+\w+\s+(?P<name>.+?)\s+"
        rf"(?P<codes>B\.?\s*P\.?\s*M?\.?|B\.?\s*P\.?|P\.?\s*M?\.?|B\.?|P\.?|M\.?)\b",
        re.IGNORECASE,
    )

    for match in pattern.finditer(text):
        month_name = match.group("month_first") or match.group("month_second")
        day = match.group("day_first") or match.group("day_second")
        raw_name = match.group("name")
        codes = match.group("codes")

        holiday = create_holiday_object(
            year=year,
            month_name=month_name,
            day=day,
            raw_name=raw_name,
            codes=codes,
            source_url=url
        )

        holidays.append(holiday)

    return holidays

def remove_duplicates(holidays):
    unique = {}

    for holiday in holidays:
        key = f"{holiday['date']}::{holiday['name']}"
        unique[key] = holiday

    return list(unique.values())

def parse_cbsl_year(year):
    html, url = fetch_cbsl_page(year)

    if html is None:
        return []

    soup = BeautifulSoup(html, "html.parser")

    holidays = parse_cbsl_tables(soup, year, url)

    if not holidays:
        print(f"Table parser found no data for {year}. Trying text fallback...")
        holidays = parse_cbsl_text_fallback(soup, year, url)

    holidays = remove_duplicates(holidays)
    holidays.sort(key=lambda h: h["date"])

    return holidays

def save_year(year):
    print(f"Generating holidays for {year}...")

    holidays = parse_cbsl_year(year)

    # A partial parse should never replace a complete, previously saved year.
    if len(holidays) < 20:
        print(f"No data saved for {year}: found only {len(holidays)} holidays; expected at least 20.")
        return False

    Path("src/data").mkdir(parents=True, exist_ok=True)

    output_file = f"src/data/{year}.json"

    if Path(output_file).exists():
        with open(output_file, "r", encoding="utf-8") as file:
            existing_holidays = json.load(file)

        existing_by_id = {holiday["id"]: holiday for holiday in existing_holidays}
        for holiday in holidays:
            existing = existing_by_id.get(holiday["id"])
            if existing:
                old_data = {key: value for key, value in existing.items() if key != "last_updated"}
                new_data = {key: value for key, value in holiday.items() if key != "last_updated"}
                if old_data == new_data:
                    holiday["last_updated"] = existing.get("last_updated", holiday["last_updated"])

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(holidays, file, indent=2, ensure_ascii=False)

    print(f"Generated {output_file} with {len(holidays)} holidays")
    return True

def write_data_index():
    data_dir = Path("src/data")
    years = sorted(
        int(path.stem)
        for path in data_dir.glob("*.json")
        if path.stem.isdigit()
    )

    imports = [
        f'import holidays{year} from "./{year}.json" with {{ type: "json" }};'
        for year in years
    ]
    entries = [f"  {year}: holidays{year}" for year in years]
    content = "\n".join([
        "// Generated by scripts/generate_holidays.py. Do not edit by hand.",
        *imports,
        "",
        "const holidayData = {",
        ",\n".join(entries),
        "};",
        "",
        "export default holidayData;",
        ""
    ])
    (data_dir / "index.js").write_text(content, encoding="utf-8")

def save_year_range(start_year, end_year):
    generated = 0
    skipped = 0

    for year in range(start_year, end_year + 1):
        success = save_year(year)

        if success:
            generated += 1
        else:
            skipped += 1

    print("")
    print("Summary")
    print(f"Generated years: {generated}")
    print(f"Skipped years: {skipped}")

if __name__ == "__main__":
    if len(sys.argv) == 2:
        save_year(int(sys.argv[1]))

    elif len(sys.argv) == 3:
        save_year_range(int(sys.argv[1]), int(sys.argv[2]))

    else:
        current_year = datetime.now().year
        save_year_range(current_year, current_year + 1)

    write_data_index()
