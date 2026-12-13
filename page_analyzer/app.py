from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="Page Analyzer")


@app.get("/", response_class=HTMLResponse)
def index():
    return (
        "<!doctype html>"
        "<html lang='en'>"
        "<head><meta charset='utf-8'><title>Page Analyzer</title></head>"
        "<body>"
        "<h1>Page Analyzer</h1>"
        "<p>The application is running.</p>"
        "</body></html>"
    )


@app.get("/health")
def health():
    return {"status": "ok"}
