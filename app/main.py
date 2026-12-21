"""FastAPI gateway: JSON API and server-rendered reviewer UI."""

from __future__ import annotations

import hashlib
import hmac
import time
import uuid
from pathlib import Path

from fastapi import FastAPI, Form, Header, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import Settings
from app.corpus import CorpusError, load_corpus
from app.errors import AppError
from app.models import InquiryCreate, ReviewRequest
from app.providers import ModelProvider
from app.sandbox_client import SandboxClient
from app.service import WorkflowService

BASE_DIR = Path(__file__).resolve().parent
SESSION_COOKIE = "reviewer_session"


SESSION_MAX_AGE = 8 * 3600


def _sign_session(secret: str, reviewer_id: str, issued_at: int | None = None) -> str:
    timestamp = int(time.time()) if issued_at is None else issued_at
    value = f"{reviewer_id}.{timestamp}"
    signature = hmac.new(secret.encode("utf-8"), value.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{value}.{signature}"


def _verify_session(secret: str, value: str | None) -> str | None:
    if not value or "." not in value:
        return None
    reviewer_id, issued_at_text, signature = value.rsplit(".", 2)
    try:
        issued_at = int(issued_at_text)
    except ValueError:
        return None
    if issued_at > int(time.time()) or int(time.time()) - issued_at > SESSION_MAX_AGE:
        return None
    signed_value = f"{reviewer_id}.{issued_at_text}"
    expected = hmac.new(secret.encode("utf-8"), signed_value.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature, expected):
        return None
    return reviewer_id


def create_app(
    settings: Settings | None = None,
    *,
    provider: ModelProvider | None = None,
    sandbox: SandboxClient | None = None,
) -> FastAPI:
    cfg = settings or Settings.from_env()
    cfg.validate_local_trust()
    service = WorkflowService(cfg, provider=provider, sandbox=sandbox)
    app = FastAPI(title="Customer Inquiry AI Agent", version="0.1.0")
    app.state.settings = cfg
    app.state.service = service
    templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
    app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

    @app.middleware("http")
    async def restricted_local_access(request: Request, call_next):
        if cfg.local_trust_mode != "restricted":
            return await call_next(request)
        path = request.url.path
        if path == "/health" or path == "/ui/login" or path.startswith("/static/"):
            return await call_next(request)
        if path == "/" or path.startswith("/ui/"):
            if _verify_session(cfg.session_secret, request.cookies.get(SESSION_COOKIE)) is None:
                return RedirectResponse(url="/ui/login", status_code=303)
        elif path == "/inquiries" or path.startswith("/inquiries/"):
            token = request.headers.get("X-Reviewer-Token")
            if not token or not hmac.compare_digest(token, cfg.reviewer_token):
                return JSONResponse(status_code=401, content={"detail": {"code": "UNAUTHORIZED_LOCAL_ACCESS",
                                                                       "message": "로컬 접근 인증이 필요합니다."}})
        return await call_next(request)

    def csrf_for_request(request: Request) -> str:
        if cfg.local_trust_mode != "restricted":
            return ""
        cookie = request.cookies.get(SESSION_COOKIE)
        if _verify_session(cfg.session_secret, cookie) is None:
            return ""
        return hmac.new(cfg.session_secret.encode("utf-8"),
                        ("csrf:" + cookie).encode("utf-8"), hashlib.sha256).hexdigest()

    def require_ui_csrf(request: Request, submitted: str | None) -> None:
        if cfg.local_trust_mode == "restricted" and (
            not submitted or not hmac.compare_digest(submitted, csrf_for_request(request))
            or (request.headers.get("Origin") is not None
                and request.headers["Origin"].rstrip("/") != str(request.base_url).rstrip("/"))
        ):
            raise AppError(403, "INVALID_CSRF_TOKEN", "요청 검증 토큰이 올바르지 않습니다.")

    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.to_detail()})

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = []
        for error in exc.errors():
            errors.append(
                {
                    "loc": [str(part) for part in error.get("loc", [])],
                    "msg": str(error.get("msg", "invalid")),
                    "type": str(error.get("type", "invalid")),
                }
            )
        return JSONResponse(
            status_code=422,
            content={
                "detail": {
                    "code": "VALIDATION_ERROR",
                    "message": "요청 형식이 올바르지 않습니다.",
                    "errors": errors,
                }
            },
        )

    def authenticate_api(request: Request) -> str:
        token = request.headers.get("X-Reviewer-Token")
        if not token:
            raise AppError(401, "UNAUTHORIZED_REVIEWER", "검토자 토큰 헤더가 필요합니다.")
        if not hmac.compare_digest(token, cfg.reviewer_token):
            raise AppError(403, "INVALID_REVIEWER_TOKEN", "검토자 토큰이 올바르지 않습니다.")
        return cfg.reviewer_id

    def ui_reviewer(request: Request) -> str | None:
        return _verify_session(cfg.session_secret, request.cookies.get(SESSION_COOKIE))

    def render_detail(
        request: Request,
        inquiry_id: str,
        *,
        error: str | None = None,
        status_code: int = 200,
    ) -> HTMLResponse:
        data = service.get_inquiry(inquiry_id)
        reviewer = ui_reviewer(request)
        suggested_key = "ui-" + uuid.uuid4().hex[:20]
        html = templates.get_template("detail.html").render(
            request=request,
            data=data,
            reviewer=reviewer,
            error=error,
            idempotency_key=suggested_key,
            csrf_token=csrf_for_request(request),
        )
        return HTMLResponse(html, status_code=status_code)

    # ------------------------------------------------------------------- API
    @app.get("/health")
    def health() -> dict:
        if cfg.local_trust_mode == "restricted":
            return {"status": "ok", "synthetic_only": True}
        try:
            corpus = load_corpus(cfg.corpus_dir)
            corpus_info = corpus.snapshot()
        except CorpusError as exc:
            corpus_info = {"error": str(exc)}
        model_name = getattr(service.provider, "model", getattr(service.provider, "model_name", cfg.ollama_model))
        return {
            "status": "ok",
            "model_provider": cfg.model_provider,
            "model_name": model_name,
            "prompt_version": cfg.prompt_version,
            "sandbox_url": cfg.sandbox_url,
            "reviewer_id": cfg.reviewer_id,
            "corpus": corpus_info,
            "synthetic_only": True,
        }

    @app.post("/inquiries", status_code=201)
    def create_inquiry(body: InquiryCreate) -> dict:
        return service.create_inquiry(body.text, body.synthetic)

    @app.get("/inquiries")
    def list_inquiries() -> list[dict]:
        return service.list_inquiries()

    @app.get("/inquiries/{inquiry_id}")
    def get_inquiry(inquiry_id: str) -> dict:
        return service.get_inquiry(inquiry_id)

    @app.post("/inquiries/{inquiry_id}/propose")
    def propose(inquiry_id: str) -> dict:
        return service.propose(inquiry_id)

    @app.post("/inquiries/{inquiry_id}/review")
    def review(inquiry_id: str, body: ReviewRequest, request: Request) -> dict:
        reviewer_id = authenticate_api(request)
        return service.review(inquiry_id, reviewer_id, body.decision, body.proposal_hash)

    @app.post("/inquiries/{inquiry_id}/execute")
    def execute(
        inquiry_id: str,
        request: Request,
        idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    ) -> dict:
        reviewer_id = authenticate_api(request)
        if not idempotency_key:
            raise AppError(422, "IDEMPOTENCY_KEY_REQUIRED", "Idempotency-Key 헤더가 필요합니다.")
        return service.execute(inquiry_id, reviewer_id, idempotency_key)

    @app.post("/inquiries/{inquiry_id}/reconcile")
    def reconcile(inquiry_id: str, request: Request) -> dict:
        reviewer_id = authenticate_api(request)
        return service.reconcile(inquiry_id, reviewer_id)

    @app.get("/inquiries/{inquiry_id}/ticket")
    def get_ticket(inquiry_id: str) -> dict:
        return service.get_ticket(inquiry_id)

    @app.get("/inquiries/{inquiry_id}/events")
    def get_events(inquiry_id: str) -> dict:
        return {"events": service.get_events(inquiry_id)}

    # -------------------------------------------------------------------- UI
    @app.get("/", response_class=HTMLResponse)
    def ui_index(request: Request) -> HTMLResponse:
        reviewer = ui_reviewer(request)
        inquiries = service.list_inquiries()
        html = templates.get_template("index.html").render(
            request=request, inquiries=inquiries, reviewer=reviewer, error=None,
            csrf_token=csrf_for_request(request),
        )
        return HTMLResponse(html)

    @app.post("/ui/inquiries")
    def ui_create_inquiry(request: Request, text: str = Form(...), csrf_token: str = Form("")) -> HTMLResponse:
        require_ui_csrf(request, csrf_token)
        try:
            inquiry = service.create_inquiry(text, True)
        except AppError as exc:
            inquiries = service.list_inquiries()
            html = templates.get_template("index.html").render(
                request=request,
                inquiries=inquiries,
                reviewer=ui_reviewer(request),
                error=exc.message,
                csrf_token=csrf_for_request(request),
            )
            return HTMLResponse(html, status_code=exc.status_code)
        return RedirectResponse(url=f"/ui/inquiries/{inquiry['id']}", status_code=303)

    @app.get("/ui/login", response_class=HTMLResponse)
    def ui_login_form(request: Request) -> HTMLResponse:
        html = templates.get_template("login.html").render(
            request=request, error=None, reviewer=ui_reviewer(request), csrf_token=csrf_for_request(request),
        )
        return HTMLResponse(html)

    @app.post("/ui/login")
    def ui_login(request: Request, token: str = Form(...)) -> HTMLResponse:
        if not hmac.compare_digest(token, cfg.reviewer_token):
            html = templates.get_template("login.html").render(
                request=request, error="토큰이 올바르지 않습니다.", reviewer=None, csrf_token="",
            )
            return HTMLResponse(html, status_code=401)
        response = RedirectResponse(url="/", status_code=303)
        response.set_cookie(
            SESSION_COOKIE,
            _sign_session(cfg.session_secret, cfg.reviewer_id),
            httponly=True,
            samesite="lax",
            max_age=SESSION_MAX_AGE,
            path="/",
        )
        return response

    @app.post("/ui/logout")
    def ui_logout(request: Request, csrf_token: str = Form("")) -> RedirectResponse:
        require_ui_csrf(request, csrf_token)
        response = RedirectResponse(url="/", status_code=303)
        response.delete_cookie(SESSION_COOKIE, path="/")
        return response

    @app.get("/ui/inquiries/{inquiry_id}", response_class=HTMLResponse)
    def ui_detail(request: Request, inquiry_id: str) -> HTMLResponse:
        return render_detail(request, inquiry_id)

    @app.post("/ui/inquiries/{inquiry_id}/propose")
    def ui_propose(request: Request, inquiry_id: str, csrf_token: str = Form("")) -> HTMLResponse:
        require_ui_csrf(request, csrf_token)
        try:
            service.propose(inquiry_id)
        except AppError as exc:
            return render_detail(request, inquiry_id, error=exc.message, status_code=exc.status_code)
        return RedirectResponse(url=f"/ui/inquiries/{inquiry_id}", status_code=303)

    @app.post("/ui/inquiries/{inquiry_id}/review")
    def ui_review(
        request: Request,
        inquiry_id: str,
        decision: str = Form(...),
        proposal_hash: str = Form(...),
        csrf_token: str = Form(""),
    ) -> HTMLResponse:
        require_ui_csrf(request, csrf_token)
        reviewer = ui_reviewer(request)
        if reviewer is None:
            return RedirectResponse(url="/ui/login", status_code=303)
        try:
            service.review(inquiry_id, reviewer, decision, proposal_hash)
        except AppError as exc:
            return render_detail(request, inquiry_id, error=exc.message, status_code=exc.status_code)
        return RedirectResponse(url=f"/ui/inquiries/{inquiry_id}", status_code=303)

    @app.post("/ui/inquiries/{inquiry_id}/execute")
    def ui_execute(
        request: Request,
        inquiry_id: str,
        idempotency_key: str = Form(...),
        csrf_token: str = Form(""),
    ) -> HTMLResponse:
        require_ui_csrf(request, csrf_token)
        reviewer = ui_reviewer(request)
        if reviewer is None:
            return RedirectResponse(url="/ui/login", status_code=303)
        try:
            service.execute(inquiry_id, reviewer, idempotency_key)
        except AppError as exc:
            return render_detail(request, inquiry_id, error=exc.message, status_code=exc.status_code)
        return RedirectResponse(url=f"/ui/inquiries/{inquiry_id}", status_code=303)

    @app.post("/ui/inquiries/{inquiry_id}/reconcile")
    def ui_reconcile(request: Request, inquiry_id: str, csrf_token: str = Form("")) -> HTMLResponse:
        require_ui_csrf(request, csrf_token)
        reviewer = ui_reviewer(request)
        if reviewer is None:
            return RedirectResponse(url="/ui/login", status_code=303)
        try:
            service.reconcile(inquiry_id, reviewer)
        except AppError as exc:
            return render_detail(request, inquiry_id, error=exc.message, status_code=exc.status_code)
        return RedirectResponse(url=f"/ui/inquiries/{inquiry_id}", status_code=303)

    return app
