from pathlib import Path

import httpx
from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from starlette.middleware.sessions import SessionMiddleware

from .checker import fetch_page
from .config import Settings
from .db import get_session
from .models import Url, UrlCheck
from .url_utils import normalize_url

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Page Analyzer")
app.add_middleware(
    SessionMiddleware,
    secret_key=Settings().secret_key,
)

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static",
)

templates = Jinja2Templates(directory=BASE_DIR / "templates")


def add_flash(request: Request, message: str) -> None:
    messages = list(request.session.get("flash", []))
    messages.append(message)
    request.session["flash"] = messages


def get_flashes(request: Request) -> list[str]:
    return request.session.pop("flash", [])


@app.get("/", name="index")
def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "flash_messages": get_flashes(request),
            "url": "",
        },
    )


@app.get("/health", name="health")
def health():
    return {"status": "ok"}


@app.post("/urls", name="create_url")
async def create_url(
    request: Request,
    url: str = Form(""),
    session: AsyncSession = Depends(get_session),
):
    try:
        name = normalize_url(url)
    except ValueError:
        add_flash(
            request,
            "\u041d\u0435\u043a\u043e\u0440\u0440\u0435\u043a\u0442\u043d\u044b\u0439 URL",
        )
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "flash_messages": get_flashes(request),
                "url": url,
            },
            status_code=422,
        )

    existing = (
        await session.exec(select(Url).where(Url.name == name))
    ).first()

    if existing is not None:
        add_flash(
            request,
            "\u0421\u0442\u0440\u0430\u043d\u0438\u0446\u0430 \u0443\u0436\u0435 \u0441\u0443\u0449\u0435\u0441\u0442\u0432\u0443\u0435\u0442",
        )
        return RedirectResponse(
            str(request.url_for("show_url", url_id=existing.id)),
            status_code=303,
        )

    entry = Url(name=name)
    session.add(entry)

    try:
        await session.commit()
        await session.refresh(entry)
    except IntegrityError:
        await session.rollback()
        existing = (
            await session.exec(select(Url).where(Url.name == name))
        ).first()

        if existing is None:
            raise

        add_flash(
            request,
            "\u0421\u0442\u0440\u0430\u043d\u0438\u0446\u0430 \u0443\u0436\u0435 \u0441\u0443\u0449\u0435\u0441\u0442\u0432\u0443\u0435\u0442",
        )
        return RedirectResponse(
            str(request.url_for("show_url", url_id=existing.id)),
            status_code=303,
        )

    add_flash(
        request,
        "\u0421\u0442\u0440\u0430\u043d\u0438\u0446\u0430 \u0443\u0441\u043f\u0435\u0448\u043d\u043e \u0434\u043e\u0431\u0430\u0432\u043b\u0435\u043d\u0430",
    )
    return RedirectResponse(
        str(request.url_for("show_url", url_id=entry.id)),
        status_code=303,
    )


@app.get("/urls", name="list_urls")
async def list_urls(
    request: Request,
    session: AsyncSession = Depends(get_session),
):
    result = await session.exec(
        select(Url).order_by(Url.id.desc())
    )

    latest_ids = select(func.max(UrlCheck.id)).group_by(UrlCheck.url_id)
    latest_result = await session.exec(
        select(UrlCheck).where(UrlCheck.id.in_(latest_ids))
    )
    last_checks = {
        check.url_id: check for check in latest_result.all()
    }

    return templates.TemplateResponse(
        request=request,
        name="urls.html",
        context={
            "urls": result.all(),
            "last_checks": last_checks,
            "flash_messages": get_flashes(request),
        },
    )


@app.get("/urls/{url_id}", name="show_url")
async def show_url(
    request: Request,
    url_id: int,
    session: AsyncSession = Depends(get_session),
):
    entry = await session.get(Url, url_id)

    if entry is None:
        raise HTTPException(status_code=404)

    result = await session.exec(
        select(UrlCheck)
        .where(UrlCheck.url_id == url_id)
        .order_by(UrlCheck.id.desc())
    )

    return templates.TemplateResponse(
        request=request,
        name="url.html",
        context={
            "url": entry,
            "checks": result.all(),
            "flash_messages": get_flashes(request),
        },
    )


@app.post("/urls/{url_id}/checks", name="create_url_check")
async def create_url_check(
    request: Request,
    url_id: int,
    session: AsyncSession = Depends(get_session),
):
    entry = await session.get(Url, url_id)

    if entry is None:
        raise HTTPException(status_code=404)

    try:
        page_data = await fetch_page(entry.name)
    except httpx.HTTPError:
        add_flash(
            request,
            "\u041f\u0440\u043e\u0438\u0437\u043e\u0448\u043b\u0430 "
            "\u043e\u0448\u0438\u0431\u043a\u0430 "
            "\u043f\u0440\u0438 "
            "\u043f\u0440\u043e\u0432\u0435\u0440\u043a\u0435",
        )
        return RedirectResponse(
            str(request.url_for("show_url", url_id=url_id)),
            status_code=303,
        )

    check = UrlCheck(
        url_id=url_id,
        status_code=page_data.status_code,
        h1=page_data.h1,
        title=page_data.title,
        description=page_data.description,
    )
    session.add(check)
    await session.commit()

    add_flash(
        request,
        "\u0421\u0442\u0440\u0430\u043d\u0438\u0446\u0430 "
        "\u0443\u0441\u043f\u0435\u0448\u043d\u043e "
        "\u043f\u0440\u043e\u0432\u0435\u0440\u0435\u043d\u0430",
    )

    return RedirectResponse(
        str(request.url_for("show_url", url_id=url_id)),
        status_code=303,
    )
