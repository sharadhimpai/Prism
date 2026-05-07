"""
Onboarding Page Object Model (POM) for Zupaloop.

Covers:
  Step 1 — Name            (/name-onboarding)
  Step 2 — Team Size       (/team-size-onboarding or similar)

Base URL: https://app.sandbox.v2.zupaloop.ai
"""

from playwright.sync_api import Page, Locator, expect


class OnboardingPage:
    """
    Page Object Model for the Zupaloop Onboarding flow.
    Encapsulates all locators and reusable action methods for every
    onboarding step so tests stay thin and readable.
    """

    # Actual team-size option labels as rendered in the UI (Step 2 of 3)
    TEAM_SIZE_OPTIONS = [
        "Just me",
        "With a team",
        "Small organization",
        "Large organization",
    ]

    # Map from visible label → radio input value attribute
    OPTION_VALUE_MAP = {
        "Just me":           "solo",
        "With a team":       "team",
        "Small organization": "small-org",
        "Large organization": "large-org",
    }

    def __init__(self, page: Page):
        self.page = page

        # ------------------------------------------------------------------ #
        #  Step 1 — Name                                                     #
        # ------------------------------------------------------------------ #
        self.first_name_input: Locator = page.get_by_role("textbox", name="Your name *")
        self.continue_button: Locator = page.get_by_role("button", name="Next: Team size")

        # Validation error locator (role=alert covers most inline errors)
        self.error_message: Locator = page.locator(
            "[role='alert'], .text-error, p[class*='text-red']"
        )

        # ------------------------------------------------------------------ #
        #  Step 2 — Team Size                                                #
        # ------------------------------------------------------------------ #
        # "Next: Your goals" button that advances from Step 2 → Step 3
        self.next_button: Locator = page.get_by_role("button", name="Next: Your goals")

        # Heading used to confirm Step 2 is loaded
        self.step2_heading: Locator = page.get_by_role(
            "heading", name="How big is your team?"
        )

    # ---------------------------------------------------------------------- #
    #  Step 1 Actions                                                        #
    # ---------------------------------------------------------------------- #

    def enter_name(self, name: str) -> None:
        """Fill the first name field. Use type() to trigger React events."""
        self.first_name_input.click()
        self.first_name_input.clear()
        self.first_name_input.type(name)

    def click_continue(self) -> None:
        """Click the Continue button (Step 1 → Step 2)."""
        self.continue_button.click()

    # ---------------------------------------------------------------------- #
    #  Step 2 Actions                                                        #
    # ---------------------------------------------------------------------- #

    def get_team_size_option(self, label: str) -> Locator:
        """
        Return the clickable option card/button for the given team-size label.
        Uses get_by_text so the locator is resilient to class / DOM changes.
        """
        return self.page.get_by_text(label, exact=True)

    def select_team_size(self, label: str) -> None:
        """Click a team-size option and wait for it to appear selected."""
        option = self.get_team_size_option(label)
        option.wait_for(state="visible", timeout=10_000)
        option.click()

    def click_next(self) -> None:
        """Click the Next button (Step 2 → Step 3)."""
        self.next_button.click()

    def wait_for_step2(self, timeout: int = 30_000) -> None:
        """Block until the Team Size step heading is visible."""
        self.step2_heading.wait_for(state="visible", timeout=timeout)

    def is_option_selected(self, label: str) -> bool:
        """
        Return True if the given team-size option is selected.
        The UI uses a hidden native <input type="radio"> with a known value
        attribute (e.g. value="solo" for "Just me"). We check its `checked`
        property via JavaScript, which is the only reliable indicator.
        """
        radio_value = self.OPTION_VALUE_MAP.get(label)
        if not radio_value:
            return False
        radio = self.page.locator(
            f"input[type='radio'][value='{radio_value}']"
        )
        if radio.count() == 0:
            return False
        return radio.evaluate("el => el.checked")

    # ---------------------------------------------------------------------- #
    #  Shared Assertions / Helpers                                           #
    # ---------------------------------------------------------------------- #

    def assert_error_visible(self) -> None:
        """Assert at least one visible error / alert message is shown."""
        expect(self.error_message.first).to_be_visible(timeout=5_000)
