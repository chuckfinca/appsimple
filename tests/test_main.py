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


def test_mobile_privacy_links_to_odeion_policy():
    """The generic mobile policy points Odeion users to Odeion's own policy."""
    response = client.get("/mobile/privacy")
    assert response.status_code == 200
    assert 'href="/mobile/odeion/privacy"' in response.text


def test_odeion_privacy_policy():
    """Odeion's policy loads and names what the app sends and to whom."""
    response = client.get("/mobile/odeion/privacy")
    assert response.status_code == 200
    assert "<h1>Odeion Privacy Policy</h1>" in response.text
    for named in ["OpenRouter", "Anthropic", "30 days", "RevenueCat", "Firebase", "Modal"]:
        assert named in response.text
    assert "Delete my data" in response.text
    assert "support@appsimple.io" in response.text


def test_odeion_privacy_policy_tells_parents_what_they_can_do():
    response = client.get("/mobile/odeion/privacy")
    for right in ["Review", "Delete", "Refuse further collection"]:
        assert f"<strong>{right}" in response.text
    assert "Ask before sending pages" in response.text


def test_unknown_mobile_page_is_not_found():
    response = client.get("/mobile/odeion/terms")
    assert response.status_code == 404
