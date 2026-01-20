LLM_EXPORT = [
    {
        "type": "function",
        "name": "execute_python_snippet",
        "description": "Runs python code snippets on the fly.",
        "parameters": {
            "type": "object",
            "code_snippet": {
                "type": "string",
                "description": "Python code that will be excuted.",
            },
            "required": ["code_snippet"],
        },
    },
    {
        "type": "function",
        "name": "execute_python_file",
        "description": "Runs python code contained inside a filename.",
        "parameters": {
            "type": "object",
            "filename": {
                "type": "string",
                "description": "Filename of python code.",
            },
            "required": ["filename"],
        },
    },
]

WS_IMPORT = 'from code_tools import *'

import subprocess
import tempfile
import sys

def execute_python_snippet(code_snippet):

    with tempfile.NamedTemporaryFile(mode='w+', suffix='.py', delete=False) as tmp_file:
        tmp_file.write(code_snippet)
        tmp_file.flush()

        process = subprocess.Popen(
            [sys.executable, tmp_file.name],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        stdout, stderr = process.communicate()

    return {
        "stdout": stdout,
        "stderr": stderr
    }

def execute_python_file(filename):

    process = subprocess.Popen(
        [sys.executable, filename],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    stdout, stderr = process.communicate()

    return {
        "stdout": stdout,
        "stderr": stderr
    }
