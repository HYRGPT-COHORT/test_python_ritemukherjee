from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse

import model as models
from database import Base, engine
from routers import api_router
from utils import AppError

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="ABC Online Shopping API",
    description="User module API for registration, products, cart, and orders",
    version="1.0.0",
    docs_url="/docs",
)


@app.exception_handler(AppError)
def handle_app_error(
    request: Request,
    exc: AppError,
):
    return PlainTextResponse(
        content=exc.detail,
        status_code=exc.status_code,
    )


@app.get(
    "/",
   response_class=PlainTextResponse,
   include_in_schema=False,
)

def health_check():
    return "ABC Online Shopping API is running"


app.include_router(api_router)