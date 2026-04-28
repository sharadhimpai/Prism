"""
Login Page Object Model (POM) for Zupaloop
Base URL: https://app.sandbox.v2.zupaloop.ai/login
"""

from playwright.sync_api import Page, expect


class LoginPage:
    """
    Page Object Model for the Zupaloop Login page.
    Encapsulates all locators and reusable action methods.
    """

    BASE_URL = "https://app.sandbox.v2.zupaloop.ai/login"

    def __init__(self, page: Page):
        self.page = page

        # --- Locators ---
        self.email_input   = page.get_by_role("textbox", name="Email *")
        self.send_code_btn = page.get_by_role("button",  name="Send code")

        self.otp_digit_1 = page.get_by_role("textbox", name="Digit 1")
        self.otp_digit_2 = page.get_by_role("textbox", name="Digit 2")
        self.otp_digit_3 = page.get_by_role("textbox", name="Digit 3")
        self.otp_digit_4 = page.get_by_role("textbox", name="Digit 4")

    # ------------------------------------------------------------------ #
    #  Navigation                                                          #
    # ------------------------------------------------------------------ #

    def navigate(self) -> None:
        """Open the login page."""
        self.page.goto(self.BASE_URL)
        self.page.wait_for_load_state("networkidle")

    # ------------------------------------------------------------------ #
    #  Actions                                                             #
    # ------------------------------------------------------------------ #

    def fill_email(self, email: str) -> None:
        """Clear and fill the email field."""
        self.email_input.clear()
        self.email_input.fill(email)

    def click_send_code(self) -> None:
        """Click the Send Code button (only when enabled — positive flows)."""
        self.send_code_btn.click()

    def click_send_code_force(self) -> None:
        """Force-click Send Code even when disabled (to test button behaviour)."""
        self.send_code_btn.click(force=True)

    def submit_email(self, email: str) -> None:
        """Fill email and click Send Code — use for POSITIVE flows only."""
        self.fill_email(email)
        self.click_send_code()

    def submit_email_negative(self, email: str) -> None:
        """
        Fill an invalid email then blur the field (Tab away).
        Do NOT click Send Code — the button is disabled for invalid input.
        Used for all NEGATIVE test cases.
        """
        self.fill_email(email)
        self.blur_email_field()

    def enter_otp(self, otp: str) -> None:
        """
        Enter a 4-digit OTP into the individual digit fields.
        Accepts a 4-character string, e.g. '1234'.
        """
        digits = list(otp)
        if len(digits) != 4:
            raise ValueError(f"OTP must be exactly 4 digits, got: {otp!r}")

        self.otp_digit_1.fill(digits[0])
        self.otp_digit_2.fill(digits[1])
        self.otp_digit_3.fill(digits[2])
        self.otp_digit_4.fill(digits[3])

    def blur_email_field(self) -> None:
        """Click outside the email field to trigger blur/validation."""
        self.page.keyboard.press("Tab")

    # ------------------------------------------------------------------ #
    #  Assertions / Helpers                                                #
    # ------------------------------------------------------------------ #

    def get_error_message(self):
        """Return a locator for any visible validation / error message."""
        # Covers common patterns: aria-role=alert, or text containing 'required' / 'invalid'
        return self.page.locator(
            "[role='alert'], .error-message, [class*='error'], "
            "[class*='invalid'], [class*='validation']"
        ).first

    def is_otp_section_visible(self) -> bool:
        """Return True if the OTP digit fields are visible on screen."""
        return self.otp_digit_1.is_visible()
