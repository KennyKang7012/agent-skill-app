"""
Cache Manager Module

負責技能元數據和 Markdown 的內存快取
"""

from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class CacheEntry:
    """快取項目"""

    def __init__(self, value: Any, ttl: Optional[int] = None):
        """
        初始化快取項目
        
        Args:
            value: 快取值
            ttl: 生存時間（秒），None 表示永不過期
        """
        self.value = value
        self.created_at = datetime.now()
        self.ttl = ttl

    def is_expired(self) -> bool:
        """檢查是否過期"""
        if self.ttl is None:
            return False
        
        expiry = self.created_at + timedelta(seconds=self.ttl)
        return datetime.now() > expiry


class CacheManager:
    """內存快取管理器"""

    def __init__(self):
        """初始化快取管理器"""
        self.metadata_cache: Dict[str, CacheEntry] = {}
        self.markdown_cache: Dict[str, CacheEntry] = {}
        self.default_ttl = 3600  # 默認 1 小時

    def cache_metadata(
        self, 
        skill_id: str, 
        metadata: Dict[str, Any], 
        ttl: Optional[int] = None
    ) -> None:
        """
        快取技能元數據
        
        Args:
            skill_id: 技能識別符
            metadata: 元數據字典
            ttl: 生存時間（秒），None 使用默認值
        """
        if ttl is None:
            ttl = self.default_ttl
        
        self.metadata_cache[skill_id] = CacheEntry(metadata, ttl)
        logger.debug(f"Cached metadata for skill: {skill_id}")

    def get_cached_metadata(self, skill_id: str) -> Optional[Dict[str, Any]]:
        """
        獲取快取的技能元數據
        
        Args:
            skill_id: 技能識別符
            
        Returns:
            元數據字典或 None
        """
        if skill_id not in self.metadata_cache:
            return None
        
        entry = self.metadata_cache[skill_id]
        if entry.is_expired():
            del self.metadata_cache[skill_id]
            logger.debug(f"Metadata cache expired for skill: {skill_id}")
            return None
        
        return entry.value

    def cache_markdown(
        self, 
        skill_id: str, 
        markdown: str, 
        ttl: Optional[int] = None
    ) -> None:
        """
        快取技能的 Markdown 指令
        
        Args:
            skill_id: 技能識別符
            markdown: Markdown 內容
            ttl: 生存時間（秒），None 使用默認值
        """
        if ttl is None:
            ttl = self.default_ttl
        
        self.markdown_cache[skill_id] = CacheEntry(markdown, ttl)
        logger.debug(f"Cached markdown for skill: {skill_id}")

    def get_cached_markdown(self, skill_id: str) -> Optional[str]:
        """
        獲取快取的 Markdown 指令
        
        Args:
            skill_id: 技能識別符
            
        Returns:
            Markdown 內容或 None
        """
        if skill_id not in self.markdown_cache:
            return None
        
        entry = self.markdown_cache[skill_id]
        if entry.is_expired():
            del self.markdown_cache[skill_id]
            logger.debug(f"Markdown cache expired for skill: {skill_id}")
            return None
        
        return entry.value

    def clear_cache(self, skill_id: Optional[str] = None) -> None:
        """
        清空快取
        
        Args:
            skill_id: 特定技能識別符，None 表示清空所有快取
        """
        if skill_id is None:
            self.metadata_cache.clear()
            self.markdown_cache.clear()
            logger.debug("Cleared all cache")
        else:
            self.metadata_cache.pop(skill_id, None)
            self.markdown_cache.pop(skill_id, None)
            logger.debug(f"Cleared cache for skill: {skill_id}")

    def get_cache_stats(self) -> Dict[str, int]:
        """
        獲取快取統計信息
        
        Returns:
            統計字典
        """
        return {
            "metadata_entries": len(self.metadata_cache),
            "markdown_entries": len(self.markdown_cache),
            "total_entries": len(self.metadata_cache) + len(self.markdown_cache),
        }
