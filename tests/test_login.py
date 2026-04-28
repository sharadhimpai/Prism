"""
test_login.py — Full login module test suite for Zupaloop.

Coverage
--------
  SMOKE     : Page load, critical element visibility
  POSITIVE  : Valid email flows (mixed-case, spaces, max-length)
  NEGATIVE  : Empty submit, invalid formats, blur validation

Static OTP used throughout: 1234
Base URL  : https://app.sandbox.v2.zupaloop.ai/login
"""

import pytest
from playwright.sync_api import expect

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

VALID_EMAIL   = "testuser@sandbox.zupaloop.ai"
STATIC_OTP    = "1234"
TIMEOUT_MS    = 15_000   # explicit wait ceiling


# ===========================================================================
#  SMOKE TESTS
# ===========================================================================

class TestLoginSmoke:
    """Basic sanity checks — page loads and critical elements are present."""

    @pytest.mark.smoke
    def test_login_page_loads(self, login_page):
        expect(login_page.page).to_have_url(
            "https://app.sandbox.v2.zupaloop.ai/login"
        )

    @pytest.mark.smoke
    def test_email_field_is_visible(self, login_page):
        expect(login_page.email_input).to_be_visible()

    @pytest.mark.smoke
    def test_send_code_button_is_visible(self, login_page):
        expect(login_page.send_code_btn).to_be_visible()

    @pytest.mark.smoke
    def test_send_code_button_is_disabled_by_default(self, login_page):
        expect(login_page.send_code_btn).to_be_disabled()


# ===========================================================================
#  POSITIVE TESTS
# ===========================================================================

class TestLoginPositive:
    """Happy-path scenarios — valid emails that should trigger OTP flow."""

    # ------------------------------------------------------------------
    # Helper used across all positive tests
    # ------------------------------------------------------------------
    @staticmethod
    def _assert_otp_section_appeared(login_page) -> None:
        """
        After clicking Send Code, OTP digit fields must become visible.
        Uses an explicit timeout to handle network latency in sandbox.
        """
        expect(login_page.otp_digit_1).to_be_visible(timeout=TIMEOUT_MS)
        expect(login_page.otp_digit_2).to_be_visible(timeout=TIMEOUT_MS)
        expect(login_page.otp_digit_3).to_be_visible(timeout=TIMEOUT_MS)
        expect(login_page.otp_digit_4).to_be_visible(timeout=TIMEOUT_MS)

    # ------------------------------------------------------------------

    @pytest.mark.positive
    def test_valid_email_sends_otp(self, login_page):
        """
        TC-P-01 | Valid email → Send Code → OTP section appears.
        Verify all four OTP digit fields become visible.
        """
        login_page.submit_email(VALID_EMAIL)
        self._assert_otp_section_appeared(login_page)

    @pytest.mark.positive
    def test_valid_email_enter_otp_and_submit(self, login_page):
        """
        TC-P-02 | Valid email → Send Code → Enter OTP (1234) → success state.
        After entering the OTP the app should navigate away from /login.
        """
        login_page.submit_email(VALID_EMAIL)
        self._assert_otp_section_appeared(login_page)

        login_page.enter_otp(STATIC_OTP)

        # The app may redirect to a dashboard / home after correct OTP
        expect(login_page.page).not_to_have_url(
            "https://app.sandbox.v2.zupaloop.ai/login",
            timeout=TIMEOUT_MS,
        )

    @pytest.mark.positive
    def test_uppercase_email_sends_otp(self, login_page):
        """
        TC-P-03 | Email with UPPERCASE characters — system should normalise
        and still dispatch the OTP code.
        """
        upper_email = VALID_EMAIL.upper()
        login_page.submit_email(upper_email)
        self._assert_otp_section_appeared(login_page)

    @pytest.mark.positive
    def test_email_with_leading_trailing_spaces(self, login_page):
        """
        TC-P-04 | Email surrounded by whitespace — should be trimmed by
        the app/browser and OTP must still be sent successfully.
        """
        spaced_email = f"  {VALID_EMAIL}  "
        login_page.fill_email(spaced_email)
        login_page.click_send_code()
        self._assert_otp_section_appeared(login_page)

    @pytest.mark.positive
    def test_max_length_local_part_email(self, login_page):
        """
        TC-P-05 | Email with a 64-character local part (RFC 5321 max).
        Must be accepted and OTP section must appear.
        """
        local_part = "a" * 64                          # exactly 64 chars
        long_email = f"{local_part}@sandbox.zupaloop.ai"
        login_page.submit_email(long_email)
        self._assert_otp_section_appeared(login_page)


# ===========================================================================
#  NEGATIVE TESTS
# ===========================================================================
class TestLoginNegative:
    """Error-handling scenarios — invalid inputs should NOT trigger OTP."""

    # ------------------------------------------------------------------
    # Helper used across all negative tests
    # ------------------------------------------------------------------

    @staticmethod
    def _assert_no_otp_sent(login_page) -> None:
        """OTP section must NOT appear within 3 seconds for invalid inputs."""
        expect(login_page.otp_digit_1).not_to_be_visible(timeout=3000)

    @staticmethod
    def _assert_error_visible(login_page) -> None:
        """At least one validation/error indicator must be present."""
        error = login_page.get_error_message()
        expect(error).to_be_visible(timeout=5000)

    # ------------------------------------------------------------------
    # Test cases
    # ------------------------------------------------------------------

    @pytest.mark.negative
    def test_empty_email_shows_validation(self, login_page):
        """TC-N-01 | Empty email → Send Code disabled, blur triggers error, OTP not sent."""
        expect(login_page.send_code_btn).to_be_disabled()

        login_page.email_input.click()
        login_page.page.locator("body").click()

        self._assert_error_visible(login_page)
        self._assert_no_otp_sent(login_page)

    @pytest.mark.negative
    def test_email_missing_domain(self, login_page):
        """
        TC-N-02 | Input 'user@' (missing domain part).
        Expect button disabled, validation error, OTP not sent.
        """
        login_page.submit_email_negative("user@")
        expect(login_page.send_code_btn).to_be_disabled()
        self._assert_error_visible(login_page)
        self._assert_no_otp_sent(login_page)

    @pytest.mark.negative
    def test_email_missing_local_part(self, login_page):
        """
        TC-N-03 | Input '@domain.com' (missing local part before @).
        Expect button disabled, validation error, OTP not sent.
        """
        login_page.submit_email_negative("@domain.com")
        expect(login_page.send_code_btn).to_be_disabled()
        self._assert_error_visible(login_page)
        self._assert_no_otp_sent(login_page)

    @pytest.mark.negative
    def test_email_double_at_sign(self, login_page):
        """
        TC-N-04 | Input '.user@@gmail.com' (double @ and leading dot).
        Expect button disabled, validation error, OTP not sent.
        """
        login_page.submit_email_negative(".user@@gmail.com")
        expect(login_page.send_code_btn).to_be_disabled()
        self._assert_error_visible(login_page)
        self._assert_no_otp_sent(login_page)

    @pytest.mark.negative
    @pytest.mark.parametrize("bad_email", [
        "abc",
        "user@",
        "@domain.com",
        ".user@@gmail.com",
        "no-at-sign",
        "spaces in@email.com",
        "user@.com",
    ])
    def test_invalid_email_formats_parametrized(self, login_page, bad_email):
        """
        TC-N-05 | Parametrized sweep of known-bad email formats.
        Fill + blur only — button is disabled, so no click attempted.
        Each must surface a validation error and suppress the OTP section.
        """
        login_page.submit_email_negative(bad_email)
        expect(login_page.send_code_btn).to_be_disabled()
        self._assert_error_visible(login_page)
        self._assert_no_otp_sent(login_page)

    @pytest.mark.negative
    def test_blur_empty_field_triggers_validation(self, login_page):
        """
        TC-N-07 | Click inside the email field then tab away (blur).
        Inline / on-blur validation must fire without clicking Send Code.
        """
        login_page.email_input.click()   # focus the field
        login_page.blur_email_field()    # Tab away
        self._assert_error_visible(login_page)
        self._assert_no_otp_sent(login_page)

    @pytest.mark.negative
    def test_blur_invalid_email_triggers_validation(self, login_page):
        """
        TC-N-08 | Type a bad email then blur — inline validation must fire.
        """
        login_page.fill_email("notanemail")
        login_page.blur_email_field()
        self._assert_error_visible(login_page)
        self._assert_no_otp_sent(login_page)

    @pytest.mark.negative
    def test_send_code_button_not_proceed_on_invalid(self, login_page):
        """
        TC-N-08 | Invalid email → button stays disabled → OTP not sent.
        Verifies the button remains disabled rather than trying to click it.
        """
        login_page.submit_email_negative("invalid-email-format")
        expect(login_page.send_code_btn).to_be_disabled()
        self._assert_no_otp_sent(login_page)
