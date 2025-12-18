from config import SITE_URL, CSV_FILE
from scraper.browser import get_browser
from scraper.filters import apply_filters
from scraper.extractor import init_csv, extract_current_page
from scraper.bid_extractor import run_bid_extraction
import time

TOTAL_PAGES = 10


def scroll_to_top(page):
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(500)


def wait_for_cards_soft(page, max_wait=20):
    """
    Soft wait until tender cards appear
    """
    start = time.time()
    while time.time() - start < max_wait:
        try:
            if page.locator("div.card").count() > 0:
                return True
        except:
            pass
        page.wait_for_timeout(500)
    return False


def main():
    print("\n🟡 PHASE-1: Listing Extraction Started")

    playwright, browser, page = get_browser()
    context = page.context

    # ---- Open site ----
    page.goto(SITE_URL)
    page.wait_for_load_state("networkidle")

    # ---- Apply filters ----
    apply_filters(page)
    page.wait_for_load_state("networkidle")

    # ---- Init main CSV ----
    init_csv(CSV_FILE)

    serial_no = 1

    # ---- PHASE-1: Listing pages ----
    for page_no in range(1, TOTAL_PAGES + 1):
        print(f"\n========== PAGE {page_no} ==========")

        scroll_to_top(page)
        wait_for_cards_soft(page)

        serial_no = extract_current_page(
            page=page,
            csv_path=CSV_FILE,
            start_serial=serial_no,
            browser_context=context,
            result_csv_path=None  # ❌ NOT USED ANYMORE
        )

        if page_no < TOTAL_PAGES:
            next_page = page_no + 1
            page.evaluate(
                f"""() => {{
                    const link = document.querySelector(
                        "a.page-link[href='#page-{next_page}']"
                    );
                    if (link) link.click();
                }}"""
            )
            page.wait_for_timeout(2000)

    print("\n🟢 PHASE-1 Completed")

    # ---- PHASE-2: Bid Status Extraction ----
    print("\n🟡 PHASE-2: Bid Result Extraction Started")
    run_bid_extraction(context)

    print("\n✅ ALL PHASES COMPLETED SUCCESSFULLY")

    # ---- Close browser LAST ----
    browser.close()


if __name__ == "__main__":
    main()
