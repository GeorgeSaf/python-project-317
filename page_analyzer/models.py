from datetime import UTC, datetime

from sqlmodel import Field, SQLModel


class Url(SQLModel, table=True):
    __tablename__ = "urls"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(max_length=255, unique=True, index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class UrlCheck(SQLModel, table=True):
    __tablename__ = "url_checks"

    id: int | None = Field(default=None, primary_key=True)
    url_id: int = Field(foreign_key="urls.id", index=True)

    status_code: int | None = Field(default=None)
    h1: str | None = Field(default=None)
    title: str | None = Field(default=None)
    description: str | None = Field(default=None)

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )
