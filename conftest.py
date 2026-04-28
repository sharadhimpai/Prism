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