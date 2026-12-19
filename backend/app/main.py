from fastapi import FastAPI

from .auth.router import router as auth_router
from .health.router import router as health_router
from .tickets.router import router as tickets_router

app = FastAPI()
app.include_router(health_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(tickets_router, prefix="/api")



