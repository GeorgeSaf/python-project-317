from urllib.parse import urlparse

from pydantic import HttpUrl, TypeAdapter, ValidationError

url_adapter = TypeAdapter(HttpUrl)


def normalize_url(value: str) -> str:
    value = value.strip()

    if not value or len(value) > 255:
        raise ValueError("Invalid URL")

    try:
        validated = str(url_adapter.validate_python(value))
    except ValidationError as error:
        raise ValueError("Invalid URL") from error

    parsed = urlparse(validated)
    name = f"{parsed.scheme}://{parsed.netloc}"

    if len(name) > 255:
        raise ValueError("Invalid URL")

    return name
