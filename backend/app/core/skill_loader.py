"""
Skill Loader Module

負責從磁碟加載和解析 SKILL.md 文件（YAML frontmatter + Markdown）
"""

import os
import re
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import yaml
import logging

logger = logging.getLogger(__name__)


class SkillLoader:
    """加載和解析技能包中的 SKILL.md 文件"""

    def __init__(self, skills_dir: str):
        """
        初始化技能加載器
        
        Args:
            skills_dir: 技能包根目錄
        """
        self.skills_dir = Path(skills_dir)
        if not self.skills_dir.exists():
            self.skills_dir.mkdir(parents=True)

    def load_skill_metadata(self, skill_id: str) -> Optional[Dict[str, Any]]:
        """
        加載技能的元數據（YAML frontmatter）
        
        Args:
            skill_id: 技能識別符
            
        Returns:
            元數據字典，包含 name, description, operations 等
        """
        try:
            skill_path = self.skills_dir / skill_id / "SKILL.md"
            if not skill_path.exists():
                logger.error(f"SKILL.md not found for skill: {skill_id}")
                return None

            with open(skill_path, "r", encoding="utf-8") as f:
                content = f.read()

            # 解析 YAML frontmatter
            yaml_data, _ = self._extract_frontmatter(content)
            
            if yaml_data:
                yaml_data["skill_id"] = skill_id
                return yaml_data
            
            return None
            
        except Exception as e:
            logger.error(f"Error loading metadata for skill {skill_id}: {e}")
            return None

    def load_skill_markdown(self, skill_id: str) -> Optional[str]:
        """
        加載技能的 Markdown 指令部分（第二層）
        
        Args:
            skill_id: 技能識別符
            
        Returns:
            Markdown 指令內容
        """
        try:
            skill_path = self.skills_dir / skill_id / "SKILL.md"
            if not skill_path.exists():
                return None

            with open(skill_path, "r", encoding="utf-8") as f:
                content = f.read()

            # 提取 Markdown 部分
            _, markdown = self._extract_frontmatter(content)
            return markdown

        except Exception as e:
            logger.error(f"Error loading markdown for skill {skill_id}: {e}")
            return None

    def list_skills(self) -> List[Dict[str, Any]]:
        """
        列表所有可用技能的元數據
        
        Returns:
            技能元數據列表
        """
        skills = []
        
        if not self.skills_dir.exists():
            return skills

        for skill_dir in self.skills_dir.iterdir():
            if skill_dir.is_dir():
                metadata = self.load_skill_metadata(skill_dir.name)
                if metadata:
                    skills.append(metadata)

        return skills

    def _extract_frontmatter(self, content: str) -> Tuple[Optional[Dict], str]:
        """
        從文件內容提取 YAML frontmatter 和 Markdown
        
        Args:
            content: 完整文件內容
            
        Returns:
            (YAML 字典, Markdown 字符串)
        """
        # 查找 --- 分隔符
        pattern = r"^---\s*\n(.*?)\n---\s*\n(.*)$"
        match = re.match(pattern, content, re.DOTALL)
        
        if not match:
            logger.warning("No frontmatter found")
            return None, content

        yaml_str = match.group(1)
        markdown = match.group(2).strip()

        try:
            yaml_data = yaml.safe_load(yaml_str)
            return yaml_data, markdown
        except yaml.YAMLError as e:
            logger.error(f"Error parsing YAML frontmatter: {e}")
            return None, content

    def validate_skill(self, skill_id: str) -> bool:
        """
        驗證技能包結構是否完整
        
        Args:
            skill_id: 技能識別符
            
        Returns:
            驗證是否通過
        """
        skill_dir = self.skills_dir / skill_id
        
        # 檢查目錄存在
        if not skill_dir.is_dir():
            logger.error(f"Skill directory not found: {skill_dir}")
            return False
        
        # 檢查 SKILL.md 存在
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            logger.error(f"SKILL.md not found: {skill_md}")
            return False
        
        # 檢查 scripts 目錄存在
        scripts_dir = skill_dir / "scripts"
        if not scripts_dir.is_dir():
            logger.error(f"scripts directory not found: {scripts_dir}")
            return False
        
        # 檢查 operations 定義中的 handler 文件是否存在
        metadata = self.load_skill_metadata(skill_id)
        if not metadata or "operations" not in metadata:
            logger.error(f"No operations defined for skill: {skill_id}")
            return False
        
        for operation in metadata["operations"]:
            handler_file = scripts_dir / operation.get("handler")
            if not handler_file.exists():
                logger.error(f"Handler not found: {handler_file}")
                return False
        
        return True
