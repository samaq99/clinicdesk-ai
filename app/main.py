from fastapi import FastAPI

from app.routers import auth, health, me, slots

app = FastAPI()

app.include_router(health.router)
app.include_router(me.router)
app.include_router(auth.router)
app.include_router(slots.router)
