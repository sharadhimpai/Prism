import pytest
from playwright.sync_api import expect

class TestStep1Name:
    """
    Test suite for Step 1 of the Onboarding Flow (Name).
    """

    @pytest.mark.smoke
    def test_step1_name_renders(self, new_user_page):
        """
        Verify that the Name step renders correctly after new user login.
        """
        expect(new_user_page.first_name_input).to_be_visible()
        expect(new_user_page.last_name_input).to_be_visible()
        expect(new_user_page.company_name_input).to_be_visible()

    @pytest.mark.positive
    def test_step1_valid_name_proceeds(self, new_user_page):
        """
        Verify that entering a valid first, last name, and company name allows the user to proceed.
        """
        new_user_page.fill_name("John", "Doe", "Acme Corp")
        new_user_page.submit_step()
        
        # Verify it moves to the next step (Team Size) or a generic welcome screen
        # We can wait for the previous fields to disappear or check URL
        expect(new_user_page.first_name_input).to_be_hidden(timeout=5000)

    @pytest.mark.negative
    def test_step1_empty_name_validation(self, new_user_page):
        """
        Verify that leaving name fields empty prevents proceeding.
        """
        new_user_page.submit_step()
        
        # Verify we are still on the Name step
        expect(new_user_page.first_name_input).to_be_visible()
        
        # Optionally verify validation message if known, e.g.:
        # expect(new_user_page.page.get_by_text("First name is required")).to_be_visible()
