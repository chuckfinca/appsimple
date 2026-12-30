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


def test_mobile_privacy_links_to_dottos_policy():
    """The generic mobile policy points Dotto users to Dotto's own policy."""
    response = client.get("/mobile/privacy")
    assert response.status_code == 200
    assert 'href="/dotto/privacy"' in response.text


def test_dotto_privacy_policy():
    """Dotto's policy loads and names what the app sends and to whom."""
    response = client.get("/dotto/privacy")
    assert response.status_code == 200
    assert "<h1>Dotto Privacy Policy</h1>" in response.text
    for named in ["OpenRouter", "Anthropic", "30 days", "RevenueCat", "Firebase", "Modal"]:
        assert named in response.text
    assert "Delete my data" in response.text
    assert "support@appsimple.io" in response.text


def test_dotto_privacy_policy_tells_parents_what_they_can_do():
    response = client.get("/dotto/privacy")
    for right in ["Review", "Delete", "Refuse further collection"]:
        assert f"<strong>{right}" in response.text
    assert "Ask before sending pages" in response.text


def test_the_policys_first_address_still_leads_to_it():
    response = client.get("/mobile/odeion/privacy", follow_redirects=False)
    assert response.status_code == 301
    assert response.headers["location"] == "/dotto/privacy"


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
