from config import SITE_URL, CSV_FILE
from scraper.browser import get_browser
from scraper.filters import apply_filters
from scraper.extractor import init_csv, extract_current_page
from scraper.bid_result import init_result_csv, extract_bid_result
from scraper.progress import show_progress, complete

MAIN_CSV = "output/main_rowdata.csv"
RESULT_CSV = "output/bid_result.csv"
TOTAL_PAGES = 20

def main():
    playwright, browser, page = get_browser()
    context = page.context

    page.goto(SITE_URL)
    page.wait_for_load_state("networkidle")
    apply_filters(page)

    init_csv(MAIN_CSV)
    init_result_csv(RESULT_CSV)

    serial_no = 1

    for _ in range(TOTAL_PAGES):
        rows = page.evaluate("""
        () => {
            const cards = document.querySelectorAll("div.card");
            const rows = [];

            cards.forEach(card => {
                let ref = "";
                const anchor = card.querySelector("a.bid_no_hover");
                if (anchor) ref = anchor.innerText.trim();

                let resultUrl = "";
                const btn = card.querySelector(
                  "input.btn.btn-primary[value='View Bid Results']"
                );
                if (btn) {
                    const onclick = btn.getAttribute("onclick");
                    if (onclick) {
                        const match = onclick.match(/https?:\\/\\/[^'"]+/);
                        if (match) resultUrl = match[0];
                    }
                }

                rows.push([ref, resultUrl]);
            });

            return rows;
        }
        """)

        for ref_no, result_url in rows:
            if result_url:
                extract_bid_result(
                    context,
                    serial_no,
                    ref_no,
                    result_url,
                    RESULT_CSV
                )
            serial_no += 1

        page.locator("a.page-link.next").click()
        page.wait_for_timeout(1500)

    print("✅ 20 pages + bid results extracted")
    page.wait_for_timeout(99999999)

if __name__ == "__main__":
    main()
