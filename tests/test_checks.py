import re
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi.testclient import TestClient

from page_analyzer import app


def test_create_checks():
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
