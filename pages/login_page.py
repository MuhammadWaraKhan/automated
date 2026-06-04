from playwright.sync_api import Page, expect


class LoginPage:
    EMAIL_INPUT = "#txtEmail"
    PASSWORD_INPUT = "#txtPassword"
    SIGN_IN_BUTTON = "#btnSignin"

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def navigate(self) -> None:
        self.page.goto(self.base_url)
        self.page.wait_for_selector(self.EMAIL_INPUT, state="visible")

    def login(self, email: str, password: str) -> None:
        self.page.fill(self.EMAIL_INPUT, email)
        self.page.fill(self.PASSWORD_INPUT, password)
        self.page.click(self.SIGN_IN_BUTTON)

    def assert_login_success(self) -> None:
        expect(self.page.locator(self.EMAIL_INPUT)).not_to_be_visible(timeout=15000)
