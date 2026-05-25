"""
Agent Module

負責協調技能加載、快取和執行
"""

from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

from .skill_loader import SkillLoader
from .cache_manager import CacheManager
from .executor import Executor

logger = logging.getLogger(__name__)


class Agent:
    """Agent 協調器"""

    def __init__(self, skills_dir: str):
        """
        初始化 Agent
        
        Args:
            skills_dir: 技能包根目錄
        """
        self.skills_dir = skills_dir
        self.skill_loader = SkillLoader(skills_dir)
        self.cache_manager = CacheManager()
        self.executor = Executor(skills_dir)
        self._initialized = False

    def initialize(self) -> None:
        """
        初始化 Agent（加載所有技能元數據到快取）
        
        在應用啟動時調用，進行第 1 層加載
        """
        logger.info("Initializing Agent...")
        
        try:
            skills = self.skill_loader.list_skills()
            
            for skill_metadata in skills:
                skill_id = skill_metadata.get("skill_id")
                if skill_id:
                    self.cache_manager.cache_metadata(skill_id, skill_metadata)
                    logger.debug(f"Initialized skill: {skill_id}")
            
            self._initialized = True
            logger.info(f"Agent initialized with {len(skills)} skills")
            
        except Exception as e:
            logger.error(f"Error during Agent initialization: {e}")

    def list_skills(self) -> List[Dict[str, Any]]:
        """
        列表所有技能（第 1 層）
        
        Returns:
            技能元數據列表
        """
        skills = []
        
        # 先從快取取得
        skill_dirs = self.skill_loader.skills_dir.iterdir()
        for skill_dir in skill_dirs:
            if skill_dir.is_dir():
                skill_id = skill_dir.name
                cached = self.cache_manager.get_cached_metadata(skill_id)
                
                if cached:
                    skills.append(cached)
                else:
                    # 從磁碟加載並快取
                    metadata = self.skill_loader.load_skill_metadata(skill_id)
                    if metadata:
                        self.cache_manager.cache_metadata(skill_id, metadata)
                        skills.append(metadata)
        
        return skills

    def get_skill_details(self, skill_id: str) -> Optional[Dict[str, Any]]:
        """
        獲取技能詳情（第 2 層）
        
        包括元數據、Markdown 指令和操作定義
        
        Args:
            skill_id: 技能識別符
            
        Returns:
            技能詳情字典
        """
        # 獲取元數據
        metadata = self.cache_manager.get_cached_metadata(skill_id)
        if not metadata:
            metadata = self.skill_loader.load_skill_metadata(skill_id)
            if not metadata:
                return None
            self.cache_manager.cache_metadata(skill_id, metadata)
        
        # 獲取 Markdown
        markdown = self.cache_manager.get_cached_markdown(skill_id)
        if not markdown:
            markdown = self.skill_loader.load_skill_markdown(skill_id)
            if markdown:
                self.cache_manager.cache_markdown(skill_id, markdown)
        
        # 組合詳情
        details = {
            **metadata,
            "markdown": markdown or "",
        }
        
        return details

    def execute_operation(
        self,
        skill_id: str,
        operation_id: str,
        input_data: Dict[str, Any],
        timeout: int = 30,
    ) -> Dict[str, Any]:
        """
        執行指定的技能操作（第 3 層）
        
        Args:
            skill_id: 技能識別符
            operation_id: 操作識別符
            input_data: 輸入數據
            timeout: 超時時間（秒）
            
        Returns:
            執行結果
        """
        start_time = datetime.now()
        
        try:
            # 驗證技能存在
            if not self.skill_loader.validate_skill(skill_id):
                return {
                    "skill_id": skill_id,
                    "operation_id": operation_id,
                    "status": "error",
                    "error": f"Invalid skill: {skill_id}",
                }
            
            # 執行操作
            result = self.executor.execute(
                skill_id=skill_id,
                operation_id=operation_id,
                input_data=input_data,
                timeout=timeout,
            )
            
            # 補充元數據
            execution_time = (datetime.now() - start_time).total_seconds()
            result.update({
                "skill_id": skill_id,
                "operation_id": operation_id,
                "execution_time": execution_time,
                "timestamp": start_time.isoformat(),
            })
            
            logger.info(
                f"Operation executed: {skill_id}/{operation_id} "
                f"status={result.get('status')} time={execution_time:.3f}s"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error executing operation: {e}")
            return {
                "skill_id": skill_id,
                "operation_id": operation_id,
                "status": "error",
                "error": str(e),
                "timestamp": start_time.isoformat(),
            }

    def get_cache_stats(self) -> Dict[str, Any]:
        """
        獲取快取統計信息
        
        Returns:
            統計字典
        """
        return {
            "cache": self.cache_manager.get_cache_stats(),
            "initialized": self._initialized,
        }
