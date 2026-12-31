import logging
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.base import BaseHTTPMiddleware

from appsimple_website import dotto_links

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        return response


app.add_middleware(SecurityHeadersMiddleware)

# --- Path Configuration ---
PROJECT_ROOT = Path(__file__).parent.parent.parent
TEMPLATES_DIR = PROJECT_ROOT / "templates"
ASSETS_DIR = PROJECT_ROOT / "assets"
STATIC_DIR = PROJECT_ROOT / "static"

# --- Mount Static Directories ---
# This serves your CSS, JS, and asset images from /assets
app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")
# This serves your favicons from /static
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static_root")

# --- Set up Templates ---
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


# --- CONDITIONAL LOCAL-ONLY ROUTES FOR ROOT STATIC FILES ---
# These routes are ONLY created when running locally.
# In production, App Engine's app.yaml handlers will serve these files.
# The `GAE_ENV` variable is automatically set to "standard" in App Engine.
if os.getenv("GAE_ENV", "").lower() != "standard":
    logger.info("Running in local development mode. Adding static file routes.")

    @app.get("/favicon.ico", include_in_schema=False)
    async def favicon():
        return FileResponse(STATIC_DIR / "favicon.ico")

    @app.get("/robots.txt", include_in_schema=False)
    async def robots():
        return FileResponse(PROJECT_ROOT / "robots.txt")


# --- Page Routes ---
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


# ... (all your other page routes: /about, /portfolio, etc. remain here) ...
@app.get("/about", response_class=HTMLResponse)
async def read_about(request: Request):
    return templates.TemplateResponse("about.html", {"request": request})


@app.get("/services", response_class=HTMLResponse)
async def read_services(request: Request):
    return templates.TemplateResponse("services.html", {"request": request})


@app.get("/process", response_class=HTMLResponse)
async def read_process(request: Request):
    return templates.TemplateResponse("process.html", {"request": request})


@app.get("/portfolio", response_class=HTMLResponse)
async def read_portfolio(request: Request):
    return templates.TemplateResponse("portfolio.html", {"request": request})


@app.get("/contact", response_class=HTMLResponse)
async def read_contact(request: Request):
    return templates.TemplateResponse("contact.html", {"request": request})


@app.get("/terms", response_class=HTMLResponse)
async def terms(request: Request):
    return templates.TemplateResponse("terms.html", {"request": request})


@app.get("/privacy", response_class=HTMLResponse)
async def privacy(request: Request):
    return templates.TemplateResponse("privacy.html", {"request": request})


@app.get("/mobile/terms", response_class=HTMLResponse)
async def mobile_terms(request: Request):
    logger.info("Rendering mobile/terms.html template")
    return templates.TemplateResponse("mobile/terms.html", {"request": request})


# One policy covers everything; these addresses lead to its parts. Apps and App Store pages link to them.
@app.get("/mobile/privacy")
async def other_apps_privacy():
    return RedirectResponse("/privacy#other-apps", status_code=301)


# Google Play asks for an address where people without the app can ask for deletion.
@app.get("/dotto/delete", response_class=HTMLResponse)
async def dotto_delete(request: Request):
    return templates.TemplateResponse("dotto_delete.html", {"request": request})


@app.get("/dotto/privacy")
@app.get("/mobile/odeion/privacy")
async def dotto_privacy():
    return RedirectResponse("/privacy#dotto", status_code=301)


# Set to the App Store address once Dotto is on sale; until then the page says it is coming.
DOTTO_APP_STORE_URL = None


@app.get("/dotto", response_class=HTMLResponse)
async def dotto(request: Request):
    return templates.TemplateResponse(
        "dotto.html", {"request": request, "app_store_url": DOTTO_APP_STORE_URL}
    )


@app.get("/dotto/play/{piece}", response_class=HTMLResponse)
async def dotto_play(request: Request, piece: str, measures: str = "", mute: str = "", speed: str = ""):
    if not dotto_links.PIECE_NAME.fullmatch(piece):
        raise HTTPException(status_code=404)
    # A piece newer than this site's list still opens in the app.
    known = dotto_links.PIECES.get(piece, {})
    query = f"?{request.url.query}" if request.url.query else ""
    link = f"https://appsimple.io{dotto_links.LINKS}{piece}{query}"
    return templates.TemplateResponse("dotto_play.html", {
        "request": request,
        "title": known.get("title", "A piano piece"),
        "composer": known.get("composer"),
        "lesson": dotto_links.lesson_words(measures, mute, speed),
        "app_store_id": dotto_links.APP_STORE_ID,
        "google_play": dotto_links.google_play_address(link) if dotto_links.IS_ON_GOOGLE_PLAY else None,
    })


@app.get("/.well-known/apple-app-site-association", include_in_schema=False)
async def apple_association():
    return dotto_links.apple_association()


@app.get("/.well-known/assetlinks.json", include_in_schema=False)
async def android_association():
    return dotto_links.android_association()


@app.get("/explore", response_class=HTMLResponse)
async def explore(request: Request):
    return templates.TemplateResponse("explore.html", {"request": request})


@app.get("/replay", response_class=HTMLResponse)
async def trace_replay(request: Request):
    return templates.TemplateResponse("replay.html", {"request": request})


@app.get("/doc/{doc_name}", response_class=HTMLResponse)
async def doc_viewer(request: Request, doc_name: str):
    filename = doc_name if doc_name.endswith(".md") else f"{doc_name}.md"
    title = doc_name.replace("-", " ").replace("_", " ")
    return templates.TemplateResponse("doc.html", {
        "request": request,
        "doc_title": title,
        "doc_filename": filename,
    })


VALID_CASE_STUDIES = [
    "bodhimind",
    "guidedmind",
    "mindtimer",
    "livewire",
    "dspy-prompt-optimization",
    "llm-evaluation-prompting",
    "a-simple-auth-kit",
    "fot-recommender",
    "llm-harness",
    "llm-server",
]


@app.get("/portfolio/{case_study_name}", response_class=HTMLResponse)
async def case_study_page(request: Request, case_study_name: str):
    if case_study_name not in VALID_CASE_STUDIES:
        raise HTTPException(status_code=404, detail="Case study not found")

    template_path = f"portfolio/{case_study_name}.html"
    logger.info(f"Rendering case study template: {template_path}")

    return templates.TemplateResponse(template_path, {"request": request})


# --- 404 Handler (Keep this at the end) ---
@app.exception_handler(404)
async def custom_404_handler(request: Request, exc: HTTPException):
    return templates.TemplateResponse("404.html", {"request": request}, status_code=404)
