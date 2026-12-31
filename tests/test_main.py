import re

import pytest
from fastapi.testclient import TestClient

from appsimple_website.main import app  # Import the app from its new location

client = TestClient(app)


def test_read_root():
    """Test that the homepage loads successfully."""
    response = client.get("/")
    assert response.status_code == 200
    assert "<title>Applied AI Engineer</title>" in response.text


def test_read_portfolio():
    """Test that the portfolio page loads successfully."""
    response = client.get("/portfolio")
    assert response.status_code == 200
    assert '<h1 class="page-title">Portfolio</h1>' in response.text


@pytest.mark.parametrize("address", ["/privacy", "/terms"])
def test_the_footers_links_lead_to_a_page(address):
    assert f'href="{address}"' in client.get("/").text
    assert client.get(address).status_code == 200


def test_one_policy_has_a_part_for_each_thing_we_make():
    text = client.get("/privacy").text
    for part in ["dotto", "children", "other-apps", "website", "contact"]:
        assert f'<h2 id="{part}">' in text
        assert f'href="#{part}"' in text


def test_the_policys_links_within_the_page_lead_somewhere():
    text = client.get("/privacy").text
    for target in re.findall(r'href="#([^"]+)"', text):
        assert f'id="{target}"' in text


@pytest.mark.parametrize("address, part", [
    ("/dotto/privacy", "dotto"),
    ("/mobile/odeion/privacy", "dotto"),
    ("/mobile/privacy", "other-apps"),
])
def test_earlier_policy_addresses_lead_to_their_part(address, part):
    response = client.get(address, follow_redirects=False)
    assert response.status_code == 301
    assert response.headers["location"] == f"/privacy#{part}"


def test_dottos_part_names_what_the_app_sends_and_to_whom():
    text = client.get("/privacy").text
    for named in ["OpenRouter", "Anthropic", "30 days", "RevenueCat", "Firebase", "Modal", "Delete my data"]:
        assert named in text


def test_dottos_part_covers_android():
    text = client.get("/privacy").text
    for named in ["Google Play", "Play Integrity", "picture of your Google Account"]:
        assert named in text


def test_the_policy_says_how_long_reports_and_scans_given_to_help_are_kept():
    text = client.get("/privacy").text
    assert "Help improve scanning" in text and "Deleted a year after they were sent" in text
    assert "contains no crash-reporting software" not in text


def test_people_without_the_app_can_ask_for_deletion():
    assert 'href="/dotto/delete"' in client.get("/privacy").text
    text = client.get("/dotto/delete").text
    for named in ["Dotto", "AppSimple", "Delete my data", "mailto:support@appsimple.io", "180 days"]:
        assert named in text


def test_the_children_part_tells_parents_what_they_can_do():
    text = client.get("/privacy").text
    children = text[text.index('id="children"'):text.index('id="other-apps"')]
    for right in ["Review", "Delete", "Refuse further collection"]:
        assert f"<strong>{right}" in children


def test_unknown_mobile_page_is_not_found():
    response = client.get("/mobile/dotto/terms")
    assert response.status_code == 404


def test_dotto_page_leads_to_support_and_the_privacy_policy():
    response = client.get("/dotto")
    assert response.status_code == 200
    assert 'id="support"' in response.text
    assert "mailto:support@appsimple.io" in response.text
    assert 'href="/dotto/privacy"' in response.text


def test_dotto_page_has_no_analytics():
    assert "googletagmanager" not in client.get("/dotto").text
