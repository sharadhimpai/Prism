import pytest
from playwright.sync_api import expect

class TestStep3Goals:
    """
    Test suite for Step 3 of the Onboarding Flow (Goals).
    """

    @pytest.fixture
    def onboarding_step3(self, new_user_page):
        """
        Navigates through Step 1 and 2 to reach Step 3.
        """
        # Step 1
        new_user_page.fill_name("Alice", "Wonderland", "Mad Hatter Inc")
        new_user_page.submit_step()
        
        # Step 2
        new_user_page.select_team_size("1-10")
        new_user_page.submit_step()
        
        return new_user_page

    @pytest.mark.smoke
    def test_step3_goals_renders(self, onboarding_step3):
        """
        Verify that the Goals step renders correctly.
        """
        # Assume "Increase Productivity" is a goal option
        expect(onboarding_step3.get_goal_option("Increase Productivity")).to_be_visible()

    @pytest.mark.positive
    def test_step3_select_single_goal(self, onboarding_step3):
        """
        Verify that selecting a single goal allows the user to proceed.
        """
        onboarding_step3.select_goals(["Increase Productivity"])
        onboarding_step3.submit_step()
        
        expect(onboarding_step3.get_goal_option("Increase Productivity")).to_be_hidden(timeout=5000)

    @pytest.mark.positive
    def test_step3_select_multiple_goals(self, onboarding_step3):
        """
        Verify that selecting multiple goals allows the user to proceed.
        """
        onboarding_step3.select_goals(["Increase Productivity", "Improve Communication"])
        onboarding_step3.submit_step()
        
        expect(onboarding_step3.get_goal_option("Increase Productivity")).to_be_hidden(timeout=5000)

    @pytest.mark.negative
    def test_step3_empty_goals_validation(self, onboarding_step3):
        """
        Verify that proceeding without selecting any goals is prevented (if required by UI).
        """
        onboarding_step3.submit_step()
        
        # Assuming goals are required, we should remain on the same step
        expect(onboarding_step3.get_goal_option("Increase Productivity")).to_be_visible()
