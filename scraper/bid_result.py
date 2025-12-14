import csv
import os

HEADERS = [
    "serial_no",
    "ref_no",
    "result_url",
    "bid_number",
    "bid_status",
    "quantity",
    "bid_validity_days",
    "bid_start_datetime",
    "bid_end_datetime",
    "bid_opening_datetime",
    "avg_turnover_last_3_years",
    "experience_required_years",
    "buyer_name",
    "buyer_state",
    "organisation",
    "department",
    "office",
    "buyer_address"
]

def init_result_csv(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(HEADERS)

def extract_bid_result(context, serial_no, ref_no, result_url, csv_path):
    page = context.new_page()
    page.goto(result_url)
    page.wait_for_load_state("networkidle")

    data = page.evaluate("""
    () => {
        const getValue = (label) => {
            const nodes = Array.from(document.querySelectorAll("div"));
            for (const n of nodes) {
                if (n.innerText && n.innerText.trim().startsWith(label)) {
                    return n.innerText.split(":").slice(1).join(":").trim();
                }
            }
            return "";
        };

        return {
            bid_number: getValue("Bid Number"),
            bid_status: getValue("Bid Status"),
            quantity: getValue("Quantity"),
            bid_validity_days: getValue("Bid Validity"),
            bid_start_datetime: getValue("Bid Start Date"),
            bid_end_datetime: getValue("Bid End Date"),
            bid_opening_datetime: getValue("Bid Opening Date"),
            avg_turnover_last_3_years: getValue("Average Turn Over"),
            experience_required_years: getValue("Experience with Gov"),
            buyer_name: getValue("Name"),
            buyer_state: getValue("State"),
            organisation: getValue("Organisation"),
            department: getValue("Department"),
            office: getValue("Office"),
            buyer_address: getValue("Address")
        };
    }
    """)

    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            serial_no,
            ref_no,
            result_url,
            data["bid_number"],
            data["bid_status"],
            data["quantity"],
            data["bid_validity_days"],
            data["bid_start_datetime"],
            data["bid_end_datetime"],
            data["bid_opening_datetime"],
            data["avg_turnover_last_3_years"],
            data["experience_required_years"],
            data["buyer_name"],
            data["buyer_state"],
            data["organisation"],
            data["department"],
            data["office"],
            data["buyer_address"]
        ])

    page.close()
