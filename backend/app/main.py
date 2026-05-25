"""
FastAPI Application
"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

from app.api.endpoints import router, set_agent
from app.core.agent import Agent

# 加載環境變量
load_dotenv()


class Settings(BaseSettings):
    """應用設置"""
    
    APP_PORT: int = 8000
    APP_HOST: str = "0.0.0.0"
    DEBUG: bool = False
    SKILLS_DIR: str = "./skills"
    DEFAULT_SKILL_TIMEOUT: int = 30
    MAX_CONCURRENT_EXECUTIONS: int = 10
    ENABLE_CACHE: bool = True
    CACHE_TTL_METADATA: int = 3600
    CACHE_TTL_MARKDOWN: int = 3600

    class Config:
        env_file = ".env"
        case_sensitive = True


# 全局設置
settings = Settings()

# 配置日誌
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


# 應用生命週期事件
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    應用生命週期管理
    """
    # 啟動事件：初始化 Agent
    logger.info("Starting application...")
    
    try:
        # 創建 Agent 實例
        agent = Agent(settings.SKILLS_DIR)
        
        # 第 1 層加載：加載所有技能元數據
        agent.initialize()
        
        # 設置全局 Agent 實例
        set_agent(agent)
        
        logger.info("Agent initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize Agent: {e}")
        raise
    
    yield
    
    # 關閉事件
    logger.info("Shutting down application...")


# 創建 FastAPI 應用
app = FastAPI(
    title="Agent-Skill Framework",
    description="智能體技能框架 - 基於官方 Agent Skills 標準",
    version="0.1.0",
    lifespan=lifespan,
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 包含路由
app.include_router(router)


@app.get("/")
async def root():
    """根路由"""
    return {
        "message": "Agent-Skill Framework API",
        "docs": "/docs",
        "api_version": "0.1.0",
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.DEBUG,
    )
