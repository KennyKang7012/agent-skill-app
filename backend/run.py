#!/usr/bin/env python3
"""
應用啟動腳本
"""

import os
import sys
import uvicorn
from pathlib import Path

# 添加後端目錄到 Python 路徑
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.main import app, settings


if __name__ == "__main__":
    print(f"Starting Agent-Skill Framework API")
    print(f"  Host: {settings.APP_HOST}")
    print(f"  Port: {settings.APP_PORT}")
    print(f"  Debug: {settings.DEBUG}")
    print(f"  Skills Dir: {settings.SKILLS_DIR}")
    print()
    print(f"API Documentation: http://{settings.APP_HOST}:{settings.APP_PORT}/docs")
    print()
    
    uvicorn.run(
        app,
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.DEBUG,
        log_level="debug" if settings.DEBUG else "info",
    )
