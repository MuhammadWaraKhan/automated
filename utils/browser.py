from playwright.sync_api import Page


def keep_browser_open(page: Page) -> None:
    page.wait_for_load_state("networkidle")
    input("\nLogin complete. Press Enter to close the browser...")
