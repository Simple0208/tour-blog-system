from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from core.database import engine, Base
from models.models import *
from api import user_api, post_api, ai_api, weather_api
import os
from dotenv import load_dotenv

load_dotenv()

# 创建数据表
Base.metadata.create_all(bind=engine)

app = FastAPI(title="文旅旅游攻略博客后端API")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(user_api.router, prefix="/api/users", tags=["用户模块"])
app.include_router(post_api.router, prefix="/api/posts", tags=["攻略模块"])
app.include_router(ai_api.router, prefix="/api/ai", tags=["AI助手模块"])
app.include_router(weather_api.router, prefix="/api/weather", tags=["天气模块"])


@app.get("/")
async def root():
    return {"msg": "Tour Blog Backend API Running", "docs": "/docs"}


if __name__ == "__main__":
    port = int(os.getenv("API_PORT", 8000))
    uvicorn.run(app, host=os.getenv("API_HOST", "0.0.0.0"), port=port)
