"""
Automated UI test: verifies the top-bar "Sign In" -> account avatar swap.

Test case covered:
  1. Open the homepage.
  2. Verify the "Sign In" link is visible before login.
  3. Create a new account (sign up).
  4. After successful signup/login, verify "Sign In" is no longer shown.
  5. Verify the profile/avatar icon is visible instead, confirming login.

Setup (run once, locally — requires internet the first time to download
the Playwright browser binaries):

    pip install playwright pytest
    playwright install chromium

Run (with the Django dev server already running on 127.0.0.1:8000):

    python manage.py runserver
    # in a second terminal:
    pytest tests/test_topbar_login_swap.py -v
"""

import time
import uuid

import pytest
from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:8000"


@pytest.fixture
def unique_user():
    """A fresh, never-used email/password so the test can be re-run repeatedly."""
    suffix = uuid.uuid4().hex[:8]
    return {
        "full_name": "Test User",
        "email": f"test.user.{suffix}@example.com",
        "phone_number": "9999999999",
        "password": "TestPass123!",
    }


def test_signin_text_becomes_avatar_after_signup(page: Page, unique_user):
    # 1. Open the homepage
    page.goto(BASE_URL + "/")

    # 2. Verify "Sign In" is visible before login
    signin_link = page.locator("a.top-bar-signin", has_text="Sign In").first
    expect(signin_link).to_be_visible()

    # Avatar image should NOT exist yet
    assert page.locator("img.top-bar-account-icon").count() == 0

    # 3. Create a new account via the signup page
    page.goto(BASE_URL + "/signup/")
    page.fill("input[name='full_name']", unique_user["full_name"])
    page.fill("input[name='email']", unique_user["email"])
    page.fill("input[name='phone']", unique_user["phone_number"])
    page.fill("input[name='password']", unique_user["password"])
    page.click("button.btn-start")

    # Give the redirect a moment to complete
    page.wait_for_load_state("networkidle")

    # 4. Go back to the homepage and verify "Sign In" is gone
    page.goto(BASE_URL + "/")
    assert page.locator("a.top-bar-signin", has_text="Sign In").count() == 0

    # 5. Verify the avatar icon is now shown instead
    avatar = page.locator("img.top-bar-account-icon").first
    expect(avatar).to_be_visible()
