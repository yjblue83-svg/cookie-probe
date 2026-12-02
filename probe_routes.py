"""시험용 서버 경로 — 본 프로그램의 finder/session_routes.py와 같은 규칙.

- POST _probe/start : 본문 = 일회용 교환권 → 무작위 토큰을 HttpOnly·SameSite=Strict(https면 Secure) 쿠키로 설정
- POST _probe/end   : 쿠키 삭제
- GET  _probe/info  : 서버가 받은 요청 정보(Host·X-Forwarded-*·Origin 일치 여부·쿠키 이름 유무). 쿠키 값은 돌려주지 않는다.
같은 사이트(Origin 일치)에서 온 POST만 받는다.
"""
import hashlib
import secrets
import threading
import time
from urllib.parse import urlsplit

from starlette.responses import JSONResponse
from starlette.routing import Route

COOKIE = "probe_session"
MAX_AGE = 30 * 86400
_LOCK = threading.Lock()
TICKETS: dict[str, float] = {}   # 교환권 해시 → 만료 시각
TOKENS: dict[str, float] = {}    # 토큰 해시 → 만든 시각
_LOCAL = {"localhost", "127.0.0.1", "[::1]", "::1"}


def h(v: str) -> str:
    return hashlib.sha256(v.encode()).hexdigest()


def new_ticket() -> str:
    t = secrets.token_urlsafe(32)
    with _LOCK:
        TICKETS[h(t)] = time.time() + 120
    return t


def token_known(tok) -> bool:
    return isinstance(tok, str) and bool(tok) and h(tok) in TOKENS


def _secure(req) -> bool:
    proto = req.headers.get("x-forwarded-proto", req.url.scheme)
    return proto == "https" or (req.url.hostname or "").lower() not in _LOCAL


def _origin_check(req):
    origin = req.headers.get("origin") or ""
    hosts = {(req.headers.get(k) or "").split(",")[0].strip().lower() for k in ("x-forwarded-host", "host")} - {""}
    o = urlsplit(origin).netloc.lower() if origin else ""
    return bool(o) and o in hosts, o, sorted(hosts)


def _json(d, status=200):
    r = JSONResponse(d, status_code=status)
    r.headers["Cache-Control"] = "no-store"
    return r


async def start(req):
    ok, o, hosts = _origin_check(req)
    if not ok:
        return _json({"ok": False, "why": "origin", "origin": o, "hosts": hosts}, 403)
    body = (await req.body())[:400].decode("utf-8", "ignore").strip()
    with _LOCK:
        exp = TICKETS.pop(h(body), None) if body else None
    if not exp or exp < time.time():
        return _json({"ok": False, "why": "ticket"}, 400)
    tok = secrets.token_urlsafe(32)
    with _LOCK:
        TOKENS[h(tok)] = time.time()
    sec = _secure(req)
    r = _json({"ok": True, "secure": sec, "httponly": True, "samesite": "strict", "max_age": MAX_AGE, "path": "/"})
    r.set_cookie(COOKIE, tok, max_age=MAX_AGE, path="/", httponly=True, secure=sec, samesite="strict")
    return r


async def end(req):
    ok, o, hosts = _origin_check(req)
    if not ok:
        return _json({"ok": False, "why": "origin", "origin": o, "hosts": hosts}, 403)
    tok = req.cookies.get(COOKIE)
    if tok:
        with _LOCK:
            TOKENS.pop(h(tok), None)
    r = _json({"ok": True, "had_cookie": bool(tok)})
    r.delete_cookie(COOKIE, path="/", httponly=True, secure=_secure(req), samesite="strict")
    return r


async def info(req):
    ok, o, hosts = _origin_check(req)
    return _json({"path": req.url.path, "scheme": req.url.scheme, "host": req.headers.get("host"),
                  "x_forwarded_host": req.headers.get("x-forwarded-host"),
                  "x_forwarded_proto": req.headers.get("x-forwarded-proto"),
                  "origin": o or None, "origin_ok": ok, "secure_would_be": _secure(req),
                  "cookie_received": COOKIE in req.cookies,
                  "cookie_valid": token_known(req.cookies.get(COOKIE))})


def routes():
    return [Route("/_probe/start", start, methods=["POST"]),
            Route("/_probe/end", end, methods=["POST"]),
            Route("/_probe/info", info, methods=["GET"])]
