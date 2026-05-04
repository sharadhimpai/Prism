from playwright.sync_api import Page, expect

class OnboardingPage:
    """
    Page Object Model for the Zupaloop Onboarding flow.
    Covers the 4 steps: Name, Team Size, Goals, and Plan.
    """

    def __init__(self, page: Page):
        self.page = page

        # --- Locators: Common ---
        self.continue_btn = page.get_by_role("button", name="Continue")
        self.next_btn = page.get_by_role("button", name="Next")
        self.finish_btn = page.get_by_role("button", name="Finish")
        
        # --- Locators: Step 1 (Name) ---
        self.first_name_input = page.get_by_role("textbox", name="First Name")
        self.last_name_input = page.get_by_role("textbox", name="Last Name")
        self.company_name_input = page.get_by_role("textbox", name="Company Name")

        # --- Locators: Step 2 (Team Size) ---
        # Using placeholder text/labels depending on typical UI implementations
        # Usually these are radio buttons or selectable cards
        def get_team_size_option(size: str):
            return page.get_by_text(size, exact=True)

        self.get_team_size_option = get_team_size_option

        # --- Locators: Step 3 (Goals) ---
        def get_goal_option(goal: str):
            return page.get_by_text(goal, exact=True)
            
        self.get_goal_option = get_goal_option

        # --- Locators: Step 4 (Plan) ---
        def get_plan_option(plan_name: str):
            return page.get_by_text(plan_name, exact=True)
            
        self.get_plan_option = get_plan_option

    # ------------------------------------------------------------------ #
    #  Actions: Step 1 (Name)                                            #
    # ------------------------------------------------------------------ #

    def fill_name(self, first_name: str, last_name: str, company_name: str = None) -> None:
        """Fill first name, last name, and optionally company name."""
        self.first_name_input.fill(first_name)
        self.last_name_input.fill(last_name)
        if company_name:
            self.company_name_input.fill(company_name)

    def submit_step(self) -> None:
        """Click Continue or Next depending on which is visible."""
        if self.continue_btn.is_visible():
            self.continue_btn.click()
        elif self.next_btn.is_visible():
            self.next_btn.click()
        else:
            self.finish_btn.click()

    # ------------------------------------------------------------------ #
    #  Actions: Step 2 (Team Size)                                       #
    # ------------------------------------------------------------------ #

    def select_team_size(self, size: str) -> None:
        """Select a team size option."""
        self.get_team_size_option(size).click()

    # ------------------------------------------------------------------ #
    #  Actions: Step 3 (Goals)                                           #
    # ------------------------------------------------------------------ #

    def select_goals(self, goals: list[str]) -> None:
        """Select one or more goals."""
        for goal in goals:
            self.get_goal_option(goal).click()

    # ------------------------------------------------------------------ #
    #  Actions: Step 4 (Plan)                                            #
    # ------------------------------------------------------------------ #

    def select_plan(self, plan_name: str) -> None:
        """Select a plan."""
        self.get_plan_option(plan_name).click()

    # ------------------------------------------------------------------ #
    #  Assertions / Helpers                                              #
    # ------------------------------------------------------------------ #

    def is_step_active(self, step_heading: str) -> bool:
        """Check if a specific step heading is visible to confirm step state."""
        return self.page.get_by_role("heading", name=step_heading).is_visible()
