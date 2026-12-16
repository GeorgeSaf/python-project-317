from fastapi.testclient import TestClient

from page_analyzer import app

client = TestClient(app)


def test_home_page():
    response = client.get("/")

    assert response.status_code == 200
    assert "Page Analyzer" in response.text
    assert "\u0410\u043d\u0430\u043b\u0438\u0437\u0430\u0442\u043e\u0440 \u0441\u0442\u0440\u0430\u043d\u0438\u0446" in response.text


def test_url_form():
    html = client.get("/").text

    assert 'action="/urls"' in html
    assert 'method="post"' in html
    assert 'name="url"' in html
    assert 'id="url-name"' in html
    assert 'type="submit"' in html
    assert "value=\"\u041f\u0440\u043e\u0432\u0435\u0440\u0438\u0442\u044c\"" in html
    assert 'required=""' in html


def test_stylesheet_link():
    response = client.get("/")

    assert "/static/css/main.css" in response.text


def test_static_css():
    response = client.get("/static/css/main.css")

    assert response.status_code == 200
    assert "text/css" in response.headers["content-type"]
    assert len(response.content) > 1000

def test_brand_link():
    from bs4 import BeautifulSoup

    response = client.get("/")
    soup = BeautifulSoup(response.text, "html.parser")
    brand = soup.select_one("header nav a")

    assert brand is not None
    assert brand.get("href") == str(client.base_url).rstrip("/") + "/"
    assert brand.get_text(" ", strip=True) == "Анализатор страниц"
