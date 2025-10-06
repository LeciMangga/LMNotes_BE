from fastapi import FastAPI

from api.v1 import user_api

app = FastAPI(title="LMNotes API", version="0.1.0")

app.include_router(
    user_api.router,
    prefix="/api/v1",
)