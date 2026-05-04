import pytest
import re
from playwright.sync_api import expect

class TestStep4Plan:
    """
    Test suite for Step 4 of the Onboarding Flow (Plan).
    """

    @pytest.fixture
    def onboarding_step4(self, new_user_page):
        """
        Navigates through Steps 1, 2, and 3 to reach Step 4.
        """
        # Step 1
        new_user_page.fill_name("Bob", "Builder", "Construction Co")
        new_user_page.submit_step()
        
        # Step 2
        new_user_page.select_team_size("1-10")
        new_user_page.submit_step()
        
        # Step 3
        new_user_page.select_goals(["Increase Productivity"])
        new_user_page.submit_step()
        
        return new_user_page

    @pytest.mark.smoke
    def test_step4_plan_renders(self, onboarding_step4):
        """
        Verify that the Plan step renders correctly.
        """
        # Assume "Pro Plan" is an option
        expect(onboarding_step4.get_plan_option("Pro Plan")).to_be_visible()

    @pytest.mark.positive
    def test_step4_select_plan_completes_onboarding(self, onboarding_step4):
        """
        Verify that selecting a plan and submitting completes the onboarding.
        """
        onboarding_step4.select_plan("Pro Plan")
        onboarding_step4.submit_step()
        
        # Verify redirect to home or dashboard after onboarding
        expect(onboarding_step4.page).to_have_url(re.compile(r".*/(home|dashboard).*"), timeout=15000)

    @pytest.mark.negative
    def test_step4_empty_plan_validation(self, onboarding_step4):
        """
        Verify that proceeding without selecting a plan is prevented (if required).
        """
        onboarding_step4.submit_step()
        
        # Assuming plan selection is required, we should remain on the same step
        expect(onboarding_step4.get_plan_option("Pro Plan")).to_be_visible()
