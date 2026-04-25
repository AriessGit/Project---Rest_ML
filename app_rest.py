from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
import logging
from starlette.responses import FileResponse
import dal_users
from router_users import router as user_router
from router_ml import router as ml_router

# ── Logging configuration ──────────────────────────────────────────────
_fmt = logging.Formatter(
    fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

_root = logging.getLogger()
_root.setLevel(logging.INFO)

# Console handler — shows in PyCharm Run window
_console = logging.StreamHandler()
_console.setFormatter(_fmt)
_root.addHandler(_console)

# File handler — writes to app.log in the project folder
_file = logging.FileHandler("app.log", encoding="utf-8")
_file.setFormatter(_fmt)
_root.addHandler(_file)

logger = logging.getLogger(__name__)

app = FastAPI(title="User Training & Prediction API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    dal_users.create_table_users()
    logger.info("Application started — database initialised")

@app.get("/")
def root():
    html_path = os.path.join(os.path.dirname(__file__), "index.html")
    if os.path.exists(html_path):
        return FileResponse(html_path, media_type="text/html")
    return {"message": "API is running"}

@app.get("/index.html")
def index_page():
    html_path = os.path.join(os.path.dirname(__file__), "index.html")
    return FileResponse(html_path, media_type="text/html")

@app.get("/users.html")
def users_page():
    html_path = os.path.join(os.path.dirname(__file__), "users.html")
    return FileResponse(html_path, media_type="text/html")

@app.get("/index_particles.html")
def particles_page():
    html_path = os.path.join(os.path.dirname(__file__), "index_particles.html")
    return FileResponse(html_path, media_type="text/html")

app.include_router(user_router)
app.include_router(ml_router)