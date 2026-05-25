"""
Executor Module

負責通過子進程執行 handler 文件
"""

import json
import subprocess
from typing import Dict, Any, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class ExecutionError(Exception):
    """執行錯誤"""
    pass


class Executor:
    """技能執行引擎"""

    def __init__(self, skills_dir: str):
        """
        初始化執行器
        
        Args:
            skills_dir: 技能包根目錄
        """
        self.skills_dir = Path(skills_dir)

    def execute(
        self,
        skill_id: str,
        operation_id: str,
        input_data: Dict[str, Any],
        timeout: int = 30,
    ) -> Dict[str, Any]:
        """
        執行指定的技能操作
        
        Args:
            skill_id: 技能識別符
            operation_id: 操作識別符
            input_data: 輸入數據（字典）
            timeout: 執行超時時間（秒）
            
        Returns:
            執行結果字典
        """
        try:
            # 構建 handler 路徑
            handler_path = (
                self.skills_dir / skill_id / "scripts" / f"handler_{operation_id}.py"
            )

            if not handler_path.exists():
                raise ExecutionError(
                    f"Handler not found: {handler_path}"
                )

            # 準備子進程
            logger.info(
                f"Executing handler: {skill_id}/{operation_id}"
            )

            process = subprocess.Popen(
                ["python3", str(handler_path)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )

            try:
                # 通過 stdin 傳遞 JSON 輸入
                stdout, stderr = process.communicate(
                    input=json.dumps(input_data),
                    timeout=timeout,
                )

                # 解析 stdout 作為 JSON 結果
                if stdout:
                    result = json.loads(stdout)
                    return result
                else:
                    return {
                        "status": "error",
                        "error": "No output from handler",
                        "stderr": stderr,
                    }

            except subprocess.TimeoutExpired:
                process.kill()
                return {
                    "status": "timeout",
                    "error": f"Handler execution timeout after {timeout}s",
                }

        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON output from handler: {e}")
            return {
                "status": "error",
                "error": f"Invalid JSON output: {str(e)}",
            }
        except ExecutionError as e:
            logger.error(str(e))
            return {
                "status": "error",
                "error": str(e),
            }
        except Exception as e:
            logger.error(f"Unexpected error during execution: {e}")
            return {
                "status": "error",
                "error": f"Unexpected error: {str(e)}",
            }
