
from fastapi import FastAPI

# Создаём приложение ETS
app = FastAPI(
    title="ETS — Equipment Tracking System",
    description="Система учёта и управления оборудованием",
    version="0.1.0"
)


@app.get("/")
def root():
    return {
        "message": "ETS Backend is running!",
        "status": "online"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ETS Backend"
    }
