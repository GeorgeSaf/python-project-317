from dataclasses import dataclass

import httpx
from bs4 import BeautifulSoup


@dataclass(frozen=True)
class PageData:
    status_code: int
    h1: str | None
    title: str | None
    description: str | None


def parse_html(html: str) -> tuple[str | None, str | None, str | None]:
    soup = BeautifulSoup(html, "html.parser")

    h1_tag = soup.find("h1")
    title_tag = soup.find("title")
    meta_tag = soup.find("meta", attrs={"name": "description"})

    h1 = h1_tag.get_text(" ", strip=True) if h1_tag else None
    title = title_tag.get_text(" ", strip=True) if title_tag else None
    description = meta_tag.get("content") if meta_tag else None

    return h1, title, description


async def fetch_page(url: str) -> PageData:
    async with httpx.AsyncClient(
        follow_redirects=True,
        timeout=10.0,
    ) as client:
        response = await client.get(url)
        response.raise_for_status()

        h1, title, description = parse_html(response.text)

        return PageData(
            status_code=response.status_code,
            h1=h1,
            title=title,
            description=description,
        )
