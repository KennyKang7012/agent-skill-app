"""
Test skill loader
"""

import pytest
from pathlib import Path
from app.core.skill_loader import SkillLoader


@pytest.fixture
def skills_dir():
    """獲取示例技能目錄"""
    return str(Path(__file__).parent.parent / "skills")


def test_load_skill_metadata(skills_dir):
    """測試加載技能元數據"""
    loader = SkillLoader(skills_dir)
    metadata = loader.load_skill_metadata("text-processor")
    
    assert metadata is not None
    assert metadata["name"] == "text-processor"
    assert metadata["description"]
    assert "operations" in metadata
    assert len(metadata["operations"]) == 3


def test_load_skill_markdown(skills_dir):
    """測試加載技能 Markdown"""
    loader = SkillLoader(skills_dir)
    markdown = loader.load_skill_markdown("text-processor")
    
    assert markdown is not None
    assert "Text Processor" in markdown
    assert "Quick Start" in markdown


def test_list_skills(skills_dir):
    """測試列表技能"""
    loader = SkillLoader(skills_dir)
    skills = loader.list_skills()
    
    assert len(skills) > 0
    assert any(skill["name"] == "text-processor" for skill in skills)


def test_validate_skill(skills_dir):
    """測試技能驗證"""
    loader = SkillLoader(skills_dir)
    is_valid = loader.validate_skill("text-processor")
    
    assert is_valid is True
