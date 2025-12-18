import csv
import os

OUTPUT_DIR = "OUTPUT"
INPUT_CSV = os.path.join(OUTPUT_DIR, "main_rowdata.csv")
OUTPUT_CSV = os.path.join(OUTPUT_DIR, "bid_result.csv")

os.makedirs(OUTPUT_DIR, exist_ok=True)

HEADERS = [
    "serial_no",
    "bid_number",
    "bid_status",
    "quantity",
    "bid_validity",
    "bid_start_datetime",
    "bid_end_datetime",
    "bid_opening_datetime",
    "avg_turnover_last_3_years",
    "experience_required_years",
    "buyer_name",
    "buyer_address",
    "buyer_ministry",
    "buyer_department",
    "buyer_organisation",
    "buyer_office"
]


 
def init_output_csv():
    if not os.path.exists(OUTPUT_CSV):
        with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(HEADERS)


def read_bid_urls():
    rows = []
    with open(INPUT_CSV, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            url = row.get("bid_result_url", "").strip()
            serial = row.get("serial_no", "").strip()
            if url:
                rows.append((serial, url))
    return rows


# -------------------------------------------------
# SAFE TEXT READER (CORE – NEVER BREAKS)
# -------------------------------------------------
def safe_text(page, xpath):
    loc = page.locator(f"xpath={xpath}")
    if loc.count() > 0:
        try:
            return loc.first.inner_text().strip()
        except:
            return ""
    return ""


# -------------------------------------------------
# FIELD EXTRACTORS (ALL INDEPENDENT)
# -------------------------------------------------
def extract_bid_number(page):
    return safe_text(page, "//b[starts-with(text(),'GEM/')]")

def extract_bid_status(page):
    return safe_text(page, "//p[contains(.,'Bid Status')]/span")

def extract_quantity(page):
    return safe_text(page, "//p[contains(.,'Quantity')]/span")

def extract_bid_validity(page):
    return safe_text(page, "//p[contains(.,'Bid Validity')]/span")

def extract_bid_start_datetime(page):
    return safe_text(page, "//p[contains(.,'Bid Start Date')]/span")

def extract_bid_end_datetime(page):
    return safe_text(page, "//p[contains(.,'Bid End Date')]/span")

def extract_bid_opening_datetime(page):
    return safe_text(page, "//p[contains(.,'Bid Opening Date')]/span")

def extract_avg_turnover_last_3_years(page):
    return safe_text(
        page,
        "//span[strong[contains(text(),'Average Turn Over')]]/span"
    )

def extract_experience_required_years(page):
    return safe_text(
        page,
        "//span[strong[contains(text(),'Experience with Gov')]]/span"
    )

def extract_buyer_name(page):
    return safe_text(
        page,
        "//p[strong[contains(text(),'Name')]]/span"
    )

def extract_buyer_address(page):
    return safe_text(
        page,
        "//p[strong[contains(text(),'Address')]]/span"
    )

def extract_buyer_ministry(page):
    return safe_text(
        page,
        "//p[strong[contains(text(),'Ministry')]]/span"
    )

def extract_buyer_department(page):
    return safe_text(
        page,
        "//p[strong[contains(text(),'Department')]]/span"
    )

def extract_buyer_organisation(page):
    return safe_text(
        page,
        "//p[strong[contains(text(),'Organisation')]]/span"
    )

def extract_buyer_office(page):
    return safe_text(
        page,
        "//p[strong[contains(text(),'Office')]]/span"
    )


# -------------------------------------------------
# PHASE-2 MAIN RUNNER
# -------------------------------------------------
def run_bid_extraction(browser_context):
    if not os.path.exists(INPUT_CSV):
        print("❌ main_rowdata.csv not found.")
        return

    init_output_csv()
    bid_rows = read_bid_urls()

    if not bid_rows:
        print("ℹ️ No bid_result_url found.")
        return

    # Holder page (prevents GeM redirect issues)
    main_page = browser_context.new_page()
    main_page.goto("https://bidplus.gem.gov.in", timeout=60000)

    with open(OUTPUT_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        for serial_no, url in bid_rows:
            print(f"🔍 Phase-2: Opening bid result → {url}")

            try:
                # Open using DOM (NO reload / redirect)
                with browser_context.expect_page() as new_page_info:
                    main_page.evaluate(
                        """(u) => {
                            const a = document.createElement('a');
                            a.href = u;
                            a.target = '_blank';
                            document.body.appendChild(a);
                            a.click();
                        }""",
                        url
                    )

                result_page = new_page_info.value

                # Guaranteed content wait
                result_page.wait_for_selector(
                    "xpath=//p[contains(.,'Bid Status')]",
                    timeout=15000
                )

                bid_number = extract_bid_number(result_page)
                bid_status = extract_bid_status(result_page)
                quantity = extract_quantity(result_page)
                bid_validity = extract_bid_validity(result_page)
                bid_start_datetime = extract_bid_start_datetime(result_page)
                bid_end_datetime = extract_bid_end_datetime(result_page)
                bid_opening_datetime = extract_bid_opening_datetime(result_page)
                avg_turnover = extract_avg_turnover_last_3_years(result_page)
                experience_required = extract_experience_required_years(result_page)
                buyer_name = extract_buyer_name(result_page)
                buyer_address = extract_buyer_address(result_page)
                buyer_ministry = extract_buyer_ministry(result_page)
                buyer_department = extract_buyer_department(result_page)
                buyer_organisation = extract_buyer_organisation(result_page)
                buyer_office = extract_buyer_office(result_page)

                writer.writerow([
                    serial_no,
                    bid_number,
                    bid_status,
                    quantity,
                    bid_validity,
                    bid_start_datetime,
                    bid_end_datetime,
                    bid_opening_datetime,
                    avg_turnover,
                    experience_required,
                    buyer_name,
                    buyer_address,
                    buyer_ministry,
                    buyer_department,
                    buyer_organisation,
                    buyer_office
                ])

                print(
                    f"✅ Saved → {serial_no} | "
                    f"Bid: {bid_number or 'NA'} | "
                    f"Office: {buyer_office or 'NA'}"
                )

                result_page.close()

            except Exception as e:
                print(f"⚠️ Failed serial {serial_no}: {e}")
                writer.writerow([serial_no, "", "", "", "", "", "", "", "", "", "", "", "", "", "", ""])

    main_page.close()
    print("🟢 Phase-2 Bid extraction completed")
