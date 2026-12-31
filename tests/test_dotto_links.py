from urllib.parse import parse_qs, urlparse

from fastapi.testclient import TestClient

from appsimple_website import dotto_links
from appsimple_website.main import app

client = TestClient(app)
LESSON = "/dotto/play/chopin-prelude-op28-7?measures=5-12&mute=left&speed=75"


def test_a_link_shows_the_piece_and_the_lesson():
    text = client.get(LESSON).text
    assert "<h2>Prelude in A major, Op. 28 No. 7</h2>" in text
    assert "A lesson: a passage to repeat, right hand, 75% speed" in text
    assert "A lesson" not in client.get("/dotto/play/chopin-prelude-op28-7").text


def test_a_piece_newer_than_the_site_still_has_a_page():
    assert "A piano piece" in client.get("/dotto/play/some-new-piece").text


def test_words_in_a_link_are_not_put_on_the_page():
    text = client.get("/dotto/play/a?measures=<script>&mute=<b>&speed=<i>").text
    assert "<script>" not in text and "A lesson" not in text
    assert client.get("/dotto/play/<script>").status_code == 404


def test_the_page_leads_to_the_stores_once_dotto_is_there(monkeypatch):
    assert "apple-itunes-app" not in client.get(LESSON).text
    monkeypatch.setattr(dotto_links, "APP_STORE_ID", "123")
    monkeypatch.setattr(dotto_links, "IS_ON_GOOGLE_PLAY", True)
    text = client.get(LESSON).text
    assert 'content="app-id=123, app-clip-bundle-id=io.appsimple.dotto.Clip' in text
    assert "Get Dotto for Android" in text and "coming to" not in text


def test_google_play_hands_the_whole_link_back():
    link = f"https://appsimple.io{LESSON}"
    referrer = parse_qs(urlparse(dotto_links.google_play_address(link)).query)["referrer"][0]
    assert parse_qs(referrer) == {"dotto_link": [link]}


def test_the_phones_are_told_whose_links_these_are():
    apple = client.get("/.well-known/apple-app-site-association")
    assert apple.headers["content-type"] == "application/json"
    assert apple.json()["applinks"]["details"][0]["components"] == [{"/": "/dotto/play/*"}]
    assert apple.json()["appclips"]["apps"] == ["3E5665FPU5.io.appsimple.dotto.Clip"]
    android = client.get("/.well-known/assetlinks.json").json()[0]["target"]
    assert android["package_name"] == "io.appsimple.dotto"
    assert all(len(key.split(":")) == 32 for key in android["sha256_cert_fingerprints"])
