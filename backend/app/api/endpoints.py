"""
FastAPI Routes
"""

from fastapi import APIRouter, HTTPException, status
from typing import List
import logging

from ..models.schemas import (
    SkillMetadataResponse,
    SkillDetailsResponse,
    ExecutionRequest,
    ExecutionResponse,
    ApiResponse,
)
from ..core import Agent

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["skills"])

# 全局 Agent 實例（由 main.py 設置）
_agent: Agent = None


def set_agent(agent: Agent) -> None:
    """設置 Agent 實例"""
    global _agent
    _agent = agent


def get_agent() -> Agent:
    """獲取 Agent 實例"""
    if _agent is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Agent not initialized"
        )
    return _agent


@router.get("/health", response_model=dict)
async def health_check():
    """健康檢查"""
    return {"status": "ok"}


@router.get(
    "/skills",
    response_model=ApiResponse,
    summary="列表所有技能（第 1 層）",
)
async def list_skills():
    """
    獲取所有技能的元數據列表
    
    返回每個技能的基本信息和子操作列表
    """
    try:
        agent = get_agent()
        skills = agent.list_skills()
        
        return ApiResponse(
            code=200,
            message="success",
            data=skills,
        )
    except Exception as e:
        logger.error(f"Error listing skills: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get(
    "/skills/{skill_id}",
    response_model=ApiResponse,
    summary="獲取技能詳情（第 2 層）",
)
async def get_skill_details(skill_id: str):
    """
    獲取指定技能的詳細信息
    
    包括：
    - 元數據（name, description）
    - Markdown 指令內容
    - 所有子操作的詳細定義（input_schema, output_schema, examples）
    """
    try:
        agent = get_agent()
        skill_details = agent.get_skill_details(skill_id)
        
        if not skill_details:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Skill not found: {skill_id}",
            )
        
        return ApiResponse(
            code=200,
            message="success",
            data=skill_details,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting skill details: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post(
    "/skills/{skill_id}/{operation_id}/execute",
    response_model=ApiResponse,
    summary="執行技能操作（第 3 層）",
)
async def execute_operation(
    skill_id: str,
    operation_id: str,
    request: ExecutionRequest,
):
    """
    執行指定技能的子操作
    
    通過 stdin/stdout 調用 handler 文件，傳遞 JSON 輸入並捕獲 JSON 輸出
    """
    try:
        agent = get_agent()
        
        # 驗證技能存在
        skill_details = agent.get_skill_details(skill_id)
        if not skill_details:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Skill not found: {skill_id}",
            )
        
        # 驗證操作存在
        operations = skill_details.get("operations", [])
        operation = next(
            (op for op in operations if op.get("id") == operation_id),
            None,
        )
        if not operation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Operation not found: {operation_id}",
            )
        
        # 執行操作
        result = agent.execute_operation(
            skill_id=skill_id,
            operation_id=operation_id,
            input_data=request.dict(),
        )
        
        return ApiResponse(
            code=200,
            message="success",
            data=result,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error executing operation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get(
    "/cache/stats",
    response_model=ApiResponse,
    summary="獲取快取統計信息",
)
async def get_cache_stats():
    """獲取當前快取統計信息（用於調試）"""
    try:
        agent = get_agent()
        stats = agent.get_cache_stats()
        
        return ApiResponse(
            code=200,
            message="success",
            data=stats,
        )
    except Exception as e:
        logger.error(f"Error getting cache stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
