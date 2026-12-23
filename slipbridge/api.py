import httpx
from fastapi import Depends, FastAPI, HTTPException, Query, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from . import stake
from .store import Store, StoreError
from .testpage import PAGE

MAX_BYTES = 4 * 1024 * 1024
app = FastAPI(title="Slipbridge", version="0.2")
bearer = HTTPBearer()


def http_client():
    with httpx.Client(timeout=30) as client:
        yield client


def store(cred: HTTPAuthorizationCredentials = Depends(bearer), client=Depends(http_client)):
    current = Store(cred.credentials, client)
    try:
        current.user()
    except StoreError as exc:
        if exc.status in (401, 403):
            raise HTTPException(401, "sign in again")
        raise
    return current


@app.exception_handler(StoreError)
@app.exception_handler(httpx.HTTPError)
def upstream_error(request: Request, exc: Exception):
    return JSONResponse({"detail": "database unavailable, try again"}, status_code=502)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def test_page():
    return PAGE


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/v1/imports/stake")
def import_stake(file: UploadFile, db: Store = Depends(store)):
    raw = file.file.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, "file is larger than 4 MB")
    try:
        result = stake.parse(raw)
    except stake.ImportError_ as exc:
        raise HTTPException(422, str(exc))
    counts = db.save("stake", result.bets)
    return {**counts,
            "skipped_non_sports": result.skipped_non_sports,
            "needs_review": sum(b.status is None for b in result.bets),
            "rejected": result.rejected}


@app.get("/v1/bets")
def bets(db: Store = Depends(store),
         limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)):
    return db.list_bets(limit, offset)


@app.get("/v1/summary")
def summary(db: Store = Depends(store)):
    return db.summary()
