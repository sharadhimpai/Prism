"""
conftest.py — Shared pytest fixtures for Zupaloop automation suite.
"""

import pytest
from playwright.sync_api import sync_playwright, BrowserContext, Page
from pages.login_page import LoginPage


# ------------------------------------------------------------------ #
#  CLI options (ONLY custom — no conflicts)                          #
# ------------------------------------------------------------------ #

def pytest_addoption(parser):
    parser.addoption(
        "--browser-type",
        action="store",
        default="chromium",
        choices=["chromium", "firefox", "webkit"],
        help="Browser engine to use (default: chromium).",
    )


# ------------------------------------------------------------------ #
#  Playwright lifecycle                                              #
# ------------------------------------------------------------------ #

@pytest.fixture(scope="session")
def playwright_instance():
    with sync_playwright() as pw:
        yield pw


@pytest.fixture(scope="session")
def browser(playwright_instance, request):
    browser_type = request.config.getoption("--browser-type")

    # ✅ Built-in Playwright options (DO NOT redefine)
    headed = request.config.getoption("--headed")
    slowmo = request.config.getoption("--slowmo")

    launcher = getattr(playwright_instance, browser_type)
    browser = launcher.launch(
        headless=not headed,
        slow_mo=slowmo
    )

    yield browser
    browser.close()


# ------------------------------------------------------------------ #
#  Per-test fixtures                                                 #
# ------------------------------------------------------------------ #

@pytest.fixture()
def context(browser) -> BrowserContext:
    ctx = browser.new_context(
        viewport={"width": 1440, "height": 900},
        ignore_https_errors=True,
    )
    yield ctx
    ctx.close()


@pytest.fixture()
def page(context) -> Page:
    pg = context.new_page()
    yield pg
    pg.close()


@pytest.fixture()
def login_page(page) -> LoginPage:
    lp = LoginPage(page)
    lp.navigate()
    return lp

from utils.helpers import generate_dynamic_email
from pages.onboarding_page import OnboardingPage
import re

@pytest.fixture()
def onboarding_page(page) -> OnboardingPage:
    return OnboardingPage(page)

@pytest.fixture()
def new_user_page(login_page, onboarding_page):
    """
    Creates a new user session by generating a dynamic email, logging in, 
    and landing on the first step of the onboarding flow.
    Returns the OnboardingPage object.
    """
    email = generate_dynamic_email()
    login_page.submit_email(email)
    
    # Check if OTP is required (sometimes new user flows skip it or auto-verify in sandbox)
    try:
        # Wait up to 5 seconds to see if OTP appears
        login_page.otp_digit_1.wait_for(state="visible", timeout=5000)
        is_otp_visible = True
    except Exception:
        is_otp_visible = False

    if is_otp_visible:
        # Enter OTP
        login_page.otp_digit_1.type("1")
        login_page.otp_digit_2.type("2")
        login_page.otp_digit_3.type("3")
        login_page.otp_digit_4.type("4")
    
    # Wait for the actual onboarding step to render to avoid test flakiness
    onboarding_page.first_name_input.wait_for(state="visible", timeout=60000)
    
    return onboarding_page


@pytest.fixture()
def new_user_at_step2(new_user_page) -> "OnboardingPage":
    """
    Advances past Step 1 (Name) so every Step 2 test starts on the
    Team Size screen.  Depends on new_user_page which already handles
    dynamic email generation, OTP, and Step 1 load.
    """
    onboarding = new_user_page  # already an OnboardingPage at Step 1

    # Fill a valid name and click Continue to reach Step 2
    onboarding.enter_name("Automation User")
    onboarding.click_continue()

    # Wait until the Team Size heading is rendered
    onboarding.wait_for_step2(timeout=30_000)

    return onboarding