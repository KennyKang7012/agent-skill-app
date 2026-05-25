#!/usr/bin/env python3
"""
Text processor - lowercase operation handler.

Receives JSON input via stdin, processes, and outputs JSON to stdout.
"""

import json
import sys
from typing import Any, Dict


def handler(input_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Process the input and return output.
    
    Args:
        input_data: Dictionary with 'text' key
        
    Returns:
        Dictionary with 'result' key containing lowercased text
    """
    try:
        text = input_data.get("text", "")
        if not isinstance(text, str):
            raise ValueError("Input 'text' must be a string")
        
        result = text.lower()
        
        return {
            "status": "success",
            "result": result
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "error_type": type(e).__name__
        }


if __name__ == "__main__":
    try:
        # Read JSON from stdin
        input_data = json.load(sys.stdin)
        
        # Process
        output = handler(input_data)
        
        # Write JSON to stdout
        json.dump(output, sys.stdout)
        sys.stdout.flush()
        
    except json.JSONDecodeError as e:
        error_output = {
            "status": "error",
            "error": f"Invalid JSON input: {str(e)}",
            "error_type": "JSONDecodeError"
        }
        json.dump(error_output, sys.stdout)
        sys.stdout.flush()
        sys.exit(1)
    except Exception as e:
        error_output = {
            "status": "error",
            "error": str(e),
            "error_type": type(e).__name__
        }
        json.dump(error_output, sys.stdout)
        sys.stdout.flush()
        sys.exit(1)
