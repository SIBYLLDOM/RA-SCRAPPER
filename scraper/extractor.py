import csv
import os

BASE_URL = "https://bidplus.gem.gov.in"

HEADERS = [
    "serial_no",
    "bid_no",
    "bid_url",
    "ra_no",
    "ra_url",
    "status",
    "result_url"
]

def init_csv(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(HEADERS)

def extract_current_page(page, csv_path, start_serial):
    # 🔥 CRITICAL WAIT (fixes empty extraction)
    page.wait_for_selector("a.bid_no_hover", timeout=15000)

    rows = page.evaluate("""
    () => {
        const cards = Array.from(
            document.querySelectorAll("a.bid_no_hover")
        ).map(a => a.closest("div.card"));

        const data = [];

        cards.forEach(card => {
            if (!card) return;

            let bidNo = "", bidUrl = "";
            let raNo = "", raUrl = "";
            let resultUrl = "";

            // --- BID / RA (label based) ---
            const labels = card.querySelectorAll("span.bid_title");

            labels.forEach(label => {
                const text = label.innerText.toUpperCase();
                const next = label.nextElementSibling;

                if (!next || next.tagName !== "A") return;

                const val = next.innerText.trim();
                const href = next.getAttribute("href");

                if (text.includes("BID NO")) {
                    bidNo = val;
                    bidUrl = href ? "https://bidplus.gem.gov.in" + href : "";
                }

                if (text.includes("RA NO")) {
                    raNo = val;
                    raUrl = href ? "https://bidplus.gem.gov.in" + href : "";
                }
            });

            // --- STATUS ---
            let status = "";
            const txt = card.innerText;
            const i = txt.indexOf("Status:");
            if (i !== -1) {
                status = txt.substring(i + 7).split("\\n")[0].trim();
            }

            // --- VIEW BID RESULTS ---
            const btn = card.querySelector(
                "input.btn.btn-primary[value='View Bid Results']"
            );

            if (btn) {
                const onclick = btn.getAttribute("onclick");
                if (onclick) {
                    const m = onclick.match(/https?:\\/\\/[^'"]+/);
                    if (m) resultUrl = m[0];
                }
            }

            data.push([
                bidNo,
                bidUrl,
                raNo,
                raUrl,
                status,
                resultUrl
            ]);
        });

        return data;
    }
    """)

    serial = start_serial

    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for row in rows:
            writer.writerow([serial, *row])
            serial += 1

    return serial
