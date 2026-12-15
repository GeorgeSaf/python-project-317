from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from page_analyzer import app
from page_analyzer.url_utils import normalize_url


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("https://example.com/path?q=1", "https://example.com"),
        ("http://example.org/", "http://example.org"),
        ("https://example.com:8443/path", "https://example.com:8443"),
    ],
)
def test_normalize_url(source, expected):
    assert normalize_url(source) == expected


@pytest.mark.parametrize(
    "source",
    [
        "",
        "not-a-url",
        "ftp://example.com",
        "https://example.com/" + "a" * 256,
    ],
)
def test_invalid_url(source):
    with pytest.raises(ValueError):
        normalize_url(source)


def test_invalid_form():
    with TestClient(app) as client:
        response = client.post(
            "/urls",
            data={"url": "not-a-url"},
        )

    assert response.status_code == 422
    assert 'role="alert"' in response.text


def test_create_and_duplicate_url():
    domain = f"https://{uuid4().hex}.example.com"

    with TestClient(app) as client:
        response = client.post(
            "/urls",
            data={"url": f"{domain}/article?ref=123"},
            follow_redirects=False,
        )

        assert response.status_code == 303
        location = response.headers["location"]

        detail = client.get(location)
        assert detail.status_code == 200
        assert 'data-test="url"' in detail.text
        assert domain in detail.text

        listing = client.get("/urls")
        assert listing.status_code == 200
        assert 'data-test="urls"' in listing.text
        assert domain in listing.text

        duplicate = client.post(
            "/urls",
            data={"url": domain},
            follow_redirects=False,
        )

        assert duplicate.status_code == 303
        assert duplicate.headers["location"] == location

        detail = client.get(location)
        assert detail.status_code == 200
        assert (
            "\u0421\u0442\u0440\u0430\u043d\u0438\u0446\u0430 "
            "\u0443\u0436\u0435 "
            "\u0441\u0443\u0449\u0435\u0441\u0442\u0432\u0443\u0435\u0442"
        ) in detail.text
