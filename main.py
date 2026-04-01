from sqlalchemy import inspect, text
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.config import settings
from app.database import Base, engine
from app.routers.chat import router as chat_router
from app.routers.telegram import router as telegram_router


Base.metadata.create_all(bind=engine)


def ensure_applicant_columns():
    inspector = inspect(engine)
    columns = {column["name"] for column in inspector.get_columns("applicants")}
    statements = []
    if "telegram_chat_id" not in columns:
        statements.append("ALTER TABLE applicants ADD COLUMN telegram_chat_id VARCHAR(100)")
    if "telegram_username" not in columns:
        statements.append("ALTER TABLE applicants ADD COLUMN telegram_username VARCHAR(100)")

    if statements:
        with engine.begin() as conn:
            for statement in statements:
                conn.execute(text(statement))


ensure_applicant_columns()

app = FastAPI(title=settings.APP_NAME)
app.mount('/static', StaticFiles(directory='app/static'), name='static')
app.include_router(chat_router)
app.include_router(telegram_router)


@app.get('/')
def index():
    return FileResponse('app/static/index.html')


@app.get('/health')
def health():
    return {
        'status': 'ok',
        'app': settings.APP_NAME,
        'model': settings.OPENROUTER_MODEL,
        'api_provider': 'OpenRouter',
        'api_configured': bool(settings.OPENROUTER_API_KEY),
        'telegram_configured': bool(settings.TELEGRAM_BOT_TOKEN),
        'telegram_bot': settings.TELEGRAM_BOT_USERNAME,
    }
