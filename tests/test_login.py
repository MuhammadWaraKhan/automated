import time
from datetime import datetime
from pathlib import Path

from config.settings import BASE_URL, EMAIL, PASSWORD
from pages.login_page import LoginPage
from utils.browser import keep_browser_open
from utils.report import REPORTS_DIR, generate_login_report, open_report


def test_login(page):
    start_time = time.time()
    login_page = LoginPage(page, BASE_URL)

    login_page.navigate()
    login_page.login(EMAIL, PASSWORD)
    login_page.assert_login_success()

    page.wait_for_load_state("networkidle")
    duration = time.time() - start_time

    report_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_dir = REPORTS_DIR / f"login_{report_id}"
    report_dir.mkdir(parents=True, exist_ok=True)

    screenshot_path = report_dir / "screenshot.png"
    page.screenshot(path=str(screenshot_path), full_page=True)

    report_path = generate_login_report(
        test_name="Login Flow — Super Admin Authentication",
        status="PASSED",
        base_url=BASE_URL,
        email=EMAIL,
        screenshot_path=screenshot_path,
        duration_seconds=duration,
        report_dir=report_dir,
        page_url=page.url,
    )

    print(f"\n{'=' * 60}")
    print("  LOGIN TEST PASSED")
    print(f"  Report:  {report_path.resolve()}")
    print(f"  Screenshot: {screenshot_path.resolve()}")
    print(f"{'=' * 60}")

    open_report(report_path)
    keep_browser_open(page)
