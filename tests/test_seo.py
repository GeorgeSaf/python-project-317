from urllib.parse import urlsplit
from uuid import uuid4

import httpx
from fastapi.testclient import TestClient

from page_analyzer import app
from page_analyzer.checker import parse_html


def test_parse_html_with_tags():
    html = (
        "<html><head><title>Example &amp; Docs</title>"
        '<meta name="description" content="Brief overview">'
        "</head><body><h1>Welcome <em>back</em></h1></body></html>"
    )

    assert parse_html(html) == (
        "Welcome back",
        "Example & Docs",
        "Brief overview",
    )


def test_parse_html_without_tags():
    html = "<html><body><p>Just text</p></body></html>"

    assert parse_html(html) == (None, None, None)


def test_seo_data_saved_and_truncated(monkeypatch):
    description = "D" * 230
    html = (
        "<html><head><title>Test Page</title>"
        f'<meta name="description" content="{description}">'
        "</head><body><h1>Main <em>Heading</em></h1></body></html>"
    )

    original_client = httpx.AsyncClient

    def respond(request):
        return httpx.Response(200, text=html, request=request)

    def fake_client(*args, **kwargs):
        kwargs["transport"] = httpx.MockTransport(respond)
        return original_client(*args, **kwargs)

    monkeypatch.setattr(httpx, "AsyncClient", fake_client)

    domain = f"https://{uuid4().hex}.example.com"

    with TestClient(app) as client:
        created = client.post(
            "/urls",
            data={"url": domain},
            follow_redirects=False,
        )

        assert created.status_code == 303

        path = urlsplit(created.headers["location"]).path

        checked = client.post(
            f"{path}/checks",
            follow_redirects=False,
        )

        assert checked.status_code == 303

        detail = client.get(path)
        assert detail.status_code == 200

        table = detail.text.split(
            'data-test="checks"', 1
        )[1].split("</table>", 1)[0]

        assert "Main Heading" in table
        assert "Test Page" in table
        assert description[:197] + "..." in table
        assert description not in table
