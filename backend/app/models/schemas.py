"""
Pydantic Schemas for API
"""

from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field


class OperationSchema(BaseModel):
    """操作定義"""
    
    id: str = Field(..., description="操作識別符")
    name: str = Field(..., description="可讀名稱")
    description: str = Field(..., description="功能描述")
    handler: Optional[str] = Field(None, description="handler 文件名")
    input_schema: Optional[Dict[str, Any]] = Field(None, description="輸入 JSON Schema")
    output_schema: Optional[Dict[str, Any]] = Field(None, description="輸出 JSON Schema")
    examples: Optional[List[Dict[str, Any]]] = Field(None, description="使用示例")


class SkillMetadataResponse(BaseModel):
    """技能元數據響應（第 1 層）"""
    
    skill_id: str = Field(..., description="技能識別符")
    name: str = Field(..., description="技能名稱")
    description: str = Field(..., description="技能描述")
    operations: List[Dict[str, Any]] = Field(default_factory=list, description="子技能列表")


class SkillDetailsResponse(BaseModel):
    """技能詳情響應（第 2 層）"""
    
    skill_id: str = Field(..., description="技能識別符")
    name: str = Field(..., description="技能名稱")
    description: str = Field(..., description="技能描述")
    markdown: str = Field("", description="Markdown 指令")
    operations: List[Dict[str, Any]] = Field(default_factory=list, description="操作定義")


class ExecutionRequest(BaseModel):
    """執行請求"""
    
    class Config:
        extra = "allow"  # 允許任意額外字段


class ExecutionResponse(BaseModel):
    """執行響應（第 3 層）"""
    
    skill_id: str = Field(..., description="技能識別符")
    operation_id: str = Field(..., description="操作識別符")
    status: str = Field(..., description="執行狀態：success/error/timeout")
    result: Optional[Dict[str, Any]] = Field(None, description="執行結果")
    error: Optional[str] = Field(None, description="錯誤信息")
    error_type: Optional[str] = Field(None, description="錯誤類型")
    execution_time: float = Field(..., description="執行時間（秒）")
    timestamp: str = Field(..., description="執行時間戳")


class ApiResponse(BaseModel):
    """通用 API 響應"""
    
    code: int = Field(..., description="狀態碼")
    message: str = Field("", description="消息")
    data: Optional[Any] = Field(None, description="數據")
    errors: Optional[List[Dict[str, Any]]] = Field(None, description="錯誤列表")
