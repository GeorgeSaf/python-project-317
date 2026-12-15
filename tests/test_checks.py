import re
from urllib.parse import urlsplit
from uuid import uuid4

import httpx
import pytest
from fastapi.testclient import TestClient

from page_analyzer import app


def mock_remote(monkeypatch, status_code: int | None):
    real_client = httpx.AsyncClient

    def respond(request):
        if status_code is None:
            raise httpx.ConnectError(
                "Connection unavailable",
                request=request,
            )
        return httpx.Response(
            status_code=status_code,
            request=request,
        )

    def fake_client(*args, **kwargs):
        kwargs["transport"] = httpx.MockTransport(respond)
        return real_client(*args, **kwargs)

    monkeypatch.setattr(httpx, "AsyncClient", fake_client)


def test_create_checks(monkeypatch):
    mock_remote(monkeypatch, 200)
    domain = f"https://{uuid4().hex}.example.com"

    with TestClient(app) as client:
        created = client.post(
            "/urls",
            data={"url": domain},
            follow_redirects=False,
        )

        assert created.status_code == 303
        path = urlsplit(created.headers["location"]).path

        initial = client.get(path)
        assert initial.status_code == 200
        assert 'data-test="checks"' in initial.text
        assert f'action="{path}/checks"' in initial.text

        for _ in range(2):
            response = client.post(
                f"{path}/checks",
                follow_redirects=False,
            )
            assert response.status_code == 303
            assert urlsplit(response.headers["location"]).path == path

        detail = client.get(path)
        assert detail.status_code == 200
        assert "Страница успешно проверена" in detail.text

        table = detail.text.split(
            'data-test="checks"', 1
        )[1].split("</table>", 1)[0]

        assert table.count("<tr") == 3
        assert "200" in table

        listing = client.get("/urls")
        assert listing.status_code == 200

        row = listing.text.split(domain, 1)[1].split("</tr>", 1)[0]
        assert re.search(r"\d{4}-\d{2}-\d{2}", row)


def test_unknown_site_check():
    with TestClient(app) as client:
        response = client.post(
            "/urls/999999999/checks",
            follow_redirects=False,
        )

    assert response.status_code == 404


@pytest.mark.parametrize("status_code", [503, None])
def test_failed_check_is_not_saved(monkeypatch, status_code):
    mock_remote(monkeypatch, status_code)
    domain = f"https://{uuid4().hex}.example.com"

    with TestClient(app) as client:
        created = client.post(
            "/urls",
            data={"url": domain},
            follow_redirects=False,
        )

        assert created.status_code == 303
        path = urlsplit(created.headers["location"]).path

        response = client.post(
            f"{path}/checks",
            follow_redirects=False,
        )
        assert response.status_code == 303

        detail = client.get(path)

        assert "\u041f\u0440\u043e\u0438\u0437\u043e\u0448\u043b\u0430 \u043e\u0448\u0438\u0431\u043a\u0430 \u043f\u0440\u0438 \u043f\u0440\u043e\u0432\u0435\u0440\u043a\u0435" in detail.text

        table = detail.text.split(
            'data-test="checks"', 1
        )[1].split("</table>", 1)[0]

        assert "\u041f\u0440\u043e\u0432\u0435\u0440\u043e\u043a \u043f\u043e\u043a\u0430 \u043d\u0435\u0442" in table
