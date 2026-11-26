from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
import secrets
import string

app = FastAPI(title="TinyLink API")

# Temporary in-memory database
url_store = {}

class URLRequest(BaseModel):
    url: HttpUrl

@app.get("/healthz")
def health_check():
    return {"status": "ok"}

@app.post("/shorten")
def shorten_url(request: URLRequest):
    code = ''.join(
        secrets.choice(string.ascii_letters + string.digits)
        for _ in range(6)
    )

    url_store[code] = str(request.url)

    return {
        "code": code,
        "short_url": f"http://127.0.0.1:8000/{code}",
        "original_url": str(request.url)
    }

@app.get("/{code}")
def redirect_url(code: str):
    original_url = url_store.get(code)

    if original_url is None:
        raise HTTPException(status_code=404, detail="Short URL not found")

    return RedirectResponse(url=original_url, status_code=307)
