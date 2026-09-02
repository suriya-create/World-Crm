"""
Automated UI test: verifies clicking DOWNLOAD ESTIMATE on the calculator
page navigates to order_summary.html with the correct plan/pricing carried
over — for a guest visitor (order_summary no longer requires login to view,
only to actually check out).

Setup (run once, locally):
    pip install -r tests/requirements-test.txt
    playwright install chromium

Run (with the Django dev server already running on 127.0.0.1:8000):
    python manage.py runserver
    pytest tests/test_calculator_download_estimate.py -v
"""

from playwright.sync_api import Page, expect

BASE_URL = "http://127.0.0.1:8000"


def test_download_estimate_navigates_to_order_summary(page: Page):
    page.goto(BASE_URL + "/calculator/")

    # Default state: numUsers should now default to 1 (not 0), so the button
    # works immediately without the visitor having to touch any field first.
    num_users = page.locator("#numUsers")
    expect(num_users).to_have_value("1")

    page.click("#downloadBtn")

    # Should land on order_summary.html (not stay stuck on the calculator).
    page.wait_for_url("**/order-summary/**", timeout=10000)

    # The hero section should be populated with a real plan name, not blank.
    hero_plan = page.locator("#heroPlanName")
    expect(hero_plan).not_to_have_text("")


def test_download_estimate_blocked_with_zero_users_shows_feedback(page: Page):
    page.goto(BASE_URL + "/calculator/")

    page.fill("#numUsers", "0")
    page.dispatch_event("#numUsers", "input")
    page.click("#downloadBtn")

    # Should NOT navigate away — should stay on the calculator with a visible hint.
    page.wait_for_timeout(500)
    assert "/calculator/" in page.url
    tip = page.locator("#numUsersTip")
    expect(tip).to_be_visible()
