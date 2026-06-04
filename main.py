from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.connect import get_db
from src.routes import contacts, auth, user
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from redis.asyncio import Redis






app = FastAPI()

# Мидлвары также делают в отдельной папке, а потом импортируют сюда с помощью setup_cors(app), если from src.middlewares.cors import setup_cors
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(user.router, prefix="/api")
app.include_router(contacts.router, prefix="/api")

origins = [
    "*"
    ]


@app.get("/")
async def index():
    return {"message": "Nazar's HW11"}


@app.get('/api/healthchecker')
async def healthchecker(db: AsyncSession = Depends(get_db)):
    try:
        result = await db.execute(text('SELECT 1'))
        result = result.fetchone()
        if result is None:
            raise HTTPException(status_code=500, detail="Healthcheck failed")
        return {"message": "Healthcheck successful"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))