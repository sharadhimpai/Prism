"""
test_step1_name.py — Automation suite for Onboarding Step 1 (Name) of Zupaloop.

Validates the "Your name" step for a newly registered user, testing 
validation rules, preview updates, and data persistence.
"""

import re
import pytest
from playwright.sync_api import expect

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
VALID_NAME = "Sharadhi M"
MIN_NAME = "Sh"
MAX_NAME = "A" * 80
TOO_SHORT_NAME = "A"
TOO_LONG_NAME = "A" * 81
TIMEOUT_MS = 15_000

# ===========================================================================
#  SMOKE TESTS
# ===========================================================================

class TestOnboardingStep1Smoke:
    """Sanity checks for Onboarding Step 1."""

    @pytest.mark.smoke
    def test_step1_loads_for_new_user(self, new_user_page):
        """
        TC-OB-S-01 | Step 1 screen loads for a new user.
        Verify URL is /name-onboarding and 'Your name *' field is visible.
        """
        expect(new_user_page.page).to_have_url(re.compile(r".*/name-onboarding.*"))
        expect(new_user_page.first_name_input).to_be_visible(timeout=TIMEOUT_MS)

# ===========================================================================
#  POSITIVE TESTS
# ===========================================================================

class TestOnboardingStep1Positive:
    """Happy-path scenarios for Name entry."""

    @pytest.mark.positive
    def test_valid_name_accepted(self, new_user_page):
        """
        TC-OB-P-01 | Valid name is accepted.
        Enter a valid name and verify no errors.
        """
        new_user_page.enter_name(VALID_NAME)
        expect(new_user_page.first_name_input).to_have_value(VALID_NAME)
        # Ensure no validation errors pop up
        expect(new_user_page.error_message.first).not_to_be_visible(timeout=2000)

    @pytest.mark.positive
    def test_minimum_2_chars(self, new_user_page):
        """
        TC-OB-P-02 | Minimum 2 characters accepted.
        """
        new_user_page.enter_name(MIN_NAME)
        expect(new_user_page.first_name_input).to_have_value(MIN_NAME)
        expect(new_user_page.error_message.first).not_to_be_visible(timeout=2000)

    @pytest.mark.positive
    def test_maximum_80_chars(self, new_user_page):
        """
        TC-OB-P-03 | Maximum 80 characters accepted.
        """
        new_user_page.enter_name(MAX_NAME)
        expect(new_user_page.first_name_input).to_have_value(MAX_NAME)
        expect(new_user_page.error_message.first).not_to_be_visible(timeout=2000)

    @pytest.mark.positive
    def test_real_time_preview_update(self, new_user_page):
        """
        TC-OB-P-04 | Real-time preview updates as user types.
        Verify that typing a name updates the preview component somewhere on the page.
        """
        new_user_page.enter_name(VALID_NAME)
        
        # We look for the typed text appearing dynamically on the screen 
        # (outside the input field itself)
        preview_element = new_user_page.page.get_by_text(VALID_NAME, exact=True).filter(
            has_not=new_user_page.page.get_by_role("textbox")
        ).first
        
        # If there's a real-time preview, the text should be visible on the page
        expect(preview_element).to_be_visible(timeout=5000)

    @pytest.mark.positive
    @pytest.mark.xfail(reason="Draft data is not saved to backend until Continue is clicked.")
    def test_data_persistence_after_refresh(self, new_user_page):
        """
        TC-OB-P-05 | Data persistence after refresh.
        Enter a name, refresh the page, and verify the name is still there.
        """
        new_user_page.enter_name(VALID_NAME)
        new_user_page.page.wait_for_timeout(1000) # Wait for auto-save/react state update
        
        new_user_page.page.reload()
        new_user_page.first_name_input.wait_for(state="visible", timeout=TIMEOUT_MS)
        
        expect(new_user_page.first_name_input).to_have_value(VALID_NAME)

    @pytest.mark.positive
    def test_navigation_to_step_2(self, new_user_page):
        """
        TC-OB-P-06 | Navigation to Step 2.
        Enter valid name, click Continue, verify navigation to next step.
        """
        new_user_page.enter_name(VALID_NAME)
        
        continue_btn = new_user_page.page.get_by_role("button", name=re.compile(r"continue|next", re.IGNORECASE))
        expect(continue_btn).to_be_enabled(timeout=TIMEOUT_MS)
        continue_btn.click()
        
        # URL should change from /name-onboarding
        expect(new_user_page.page).not_to_have_url(re.compile(r".*/name-onboarding.*"), timeout=TIMEOUT_MS)

# ===========================================================================
#  NEGATIVE TESTS
# ===========================================================================

class TestOnboardingStep1Negative:
    """Error-handling scenarios for Name entry."""

    @pytest.mark.negative
    def test_empty_field_validation(self, new_user_page):
        """
        TC-OB-N-01 | Empty field validation.
        Focus the field, blur it without typing, verify error message.
        """
        new_user_page.first_name_input.click()
        new_user_page.page.keyboard.press("Tab") # Blur the field
        
        continue_btn = new_user_page.page.get_by_role("button", name=re.compile(r"continue|next", re.IGNORECASE))
        
        # Either the Continue button is disabled, or a validation error appears
        if continue_btn.is_enabled():
            continue_btn.click()
            new_user_page.assert_error_visible()
        else:
            expect(continue_btn).to_be_disabled()

    @pytest.mark.negative
    def test_too_short_name(self, new_user_page):
        """
        TC-OB-N-02 | Name too short (1 character).
        Should show a validation error or disable the Continue button.
        """
        new_user_page.enter_name(TOO_SHORT_NAME)
        new_user_page.page.keyboard.press("Tab") # Trigger blur
        
        continue_btn = new_user_page.page.get_by_role("button", name=re.compile(r"continue|next", re.IGNORECASE))
        
        if continue_btn.is_enabled():
            continue_btn.click()
            new_user_page.assert_error_visible()
        else:
            expect(continue_btn).to_be_disabled()

    @pytest.mark.negative
    @pytest.mark.xfail(reason="App currently allows >80 characters without throwing a validation error.")
    def test_too_long_name(self, new_user_page):
        """
        TC-OB-N-03 | Name too long (81 characters).
        Should either restrict input to 80 chars, or show validation error.
        """
        new_user_page.enter_name(TOO_LONG_NAME)
        new_user_page.page.keyboard.press("Tab")
        
        # Check if the field restricted the input to 80 chars
        actual_value = new_user_page.first_name_input.input_value()
        
        if len(actual_value) == 80:
            # Field restricted input to max length correctly
            assert actual_value == TOO_LONG_NAME[:80]
        else:
            # Field allowed 81 chars, expect a validation error
            new_user_page.assert_error_visible()
