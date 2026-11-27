import secrets
import string

from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
from sqlalchemy.orm import Session

from database import get_db
from models import URL


app = FastAPI(title="TinyLink API")


class URLRequest(BaseModel):
    url: HttpUrl


def generate_code(length=6):
    characters = string.ascii_letters + string.digits
    return "".join(secrets.choice(characters) for _ in range(length))


@app.get("/healthz")
def health_check():
    return {"status": "ok"}


@app.post("/shorten")
def shorten_url(request: URLRequest, db: Session = Depends(get_db)):
    code = generate_code()

    new_url = URL(
        code=code,
        original_url=str(request.url),
    )

    db.add(new_url)
    db.commit()
    db.refresh(new_url)

    return {
        "code": new_url.code,
        "short_url": f"http://localhost:8000/{new_url.code}",
        "original_url": new_url.original_url,
    }


@app.get("/{code}")
def redirect_url(code: str, db: Session = Depends(get_db)):
    url_record = db.query(URL).filter(URL.code == code).first()

    if url_record is None:
        raise HTTPException(status_code=404, detail="Short URL not found")

    return RedirectResponse(url=url_record.original_url, status_code=307)