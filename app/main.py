
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, RedirectResponse

from app.routers.equipment import router as equipment_router


# Создаём приложение ETS
app = FastAPI(
    title="ETS — Equipment Tracking System",
    description="Система учёта и управления оборудованием",
    version="0.1.0"
)

# Подключаем API оборудования
app.include_router(equipment_router)

# Путь к frontend
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


# Подключаем CSS, JavaScript и другие статические файлы
app.mount(
    "/static",
    StaticFiles(directory=FRONTEND_DIR),
    name="static"
)


# Главная страница сайта
@app.get("/site")
def website():
    return FileResponse(FRONTEND_DIR / "index.html")


# Страница входа
@app.get("/login")
def login_page():
    return FileResponse(FRONTEND_DIR / "login.html")


# Root URL redirects to the internal web interface.
@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/site", status_code=307)
