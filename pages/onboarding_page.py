"""
Onboarding Page Object Model (POM) for Zupaloop - Step 1
Base URL: https://app.sandbox.v2.zupaloop.ai/name-onboarding
"""

from playwright.sync_api import Page, expect

class OnboardingPage:
    """
    Page Object Model for the Zupaloop Onboarding flow.
    Encapsulates all locators and reusable action methods for onboarding.
    """

    def __init__(self, page: Page):
        self.page = page

        # --- Step 1 Locators ---
        self.first_name_input = page.get_by_role("textbox", name="Your name *")
        
        # Typically there's a continue or submit button to proceed to the next step
        self.continue_button = page.get_by_role("button", name="Continue")
        
        # Validation error locator (strict to avoid matching Tailwind styling classes like group-invalid:ring-error)
        self.error_message = page.locator("[role='alert'], .text-error, p[class*='text-red']")

    # ------------------------------------------------------------------ #
    #  Step 1 Actions                                                    #
    # ------------------------------------------------------------------ #

    def enter_name(self, name: str) -> None:
        """Fill the first name field. Use type to trigger real-time updates."""
        self.first_name_input.click()
        self.first_name_input.clear()
        self.first_name_input.type(name)

    def click_continue(self) -> None:
        """Click the continue button to go to Step 2."""
        self.continue_button.click()

    def get_preview_element(self):
        """
        Return the locator for the real-time preview update.
        Assuming it updates some element displaying the name.
        """
        return self.page.locator(".preview-name, .user-name-preview, [data-testid='name-preview']")

    # ------------------------------------------------------------------ #
    #  Assertions / Helpers                                              #
    # ------------------------------------------------------------------ #

    def assert_error_visible(self) -> None:
        """Assert at least one visible error / alert message is shown."""
        expect(self.error_message.first).to_be_visible(timeout=5000)
