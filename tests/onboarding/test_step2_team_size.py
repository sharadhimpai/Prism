import pytest
from playwright.sync_api import expect

class TestStep2TeamSize:
    """
    Test suite for Step 2 of the Onboarding Flow (Team Size).
    """

    @pytest.fixture
    def onboarding_step2(self, new_user_page):
        """
        Navigates through Step 1 to reach Step 2.
        """
        new_user_page.fill_name("Jane", "Smith", "Tech Innovations")
        new_user_page.submit_step()
        
        # Wait for Step 2 to render
        expect(new_user_page.first_name_input).to_be_hidden()
        # Optionally wait for a Step 2 specific element here
        return new_user_page

    @pytest.mark.smoke
    def test_step2_team_size_renders(self, onboarding_step2):
        """
        Verify that the Team Size step renders correctly.
        """
        # Assume "1-10" is an option
        expect(onboarding_step2.get_team_size_option("1-10")).to_be_visible()

    @pytest.mark.positive
    def test_step2_select_size_proceeds(self, onboarding_step2):
        """
        Verify that selecting a team size allows the user to proceed.
        """
        onboarding_step2.select_team_size("1-10")
        onboarding_step2.submit_step()
        
        # Verify it moves to the next step
        expect(onboarding_step2.get_team_size_option("1-10")).to_be_hidden(timeout=5000)

    @pytest.mark.negative
    def test_step2_empty_selection_validation(self, onboarding_step2):
        """
        Verify that proceeding without selecting a team size is prevented.
        """
        onboarding_step2.submit_step()
        
        # Verify we are still on the Team Size step
        expect(onboarding_step2.get_team_size_option("1-10")).to_be_visible()
