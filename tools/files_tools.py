LLM_EXPORT = [
    {
        "type": "function",
        "name": "list_files",
        "description": "List files on current workspace.",
    },
    {
        "type": "function",
        "name": "read_file",
        "description": "Read content from a file.",
        "parameters": {
            "type": "object",
            "filename": {
                "type": "string",
                "description": "Name of the file.",
            },
            "offset": {
                "type": "integer",
                "description": "Offset from beginning of file content.",
            },
            "required": ["filename"],
        },
    },
    {
        "type": "function",
        "name": "write_file",
        "description": "Write content into a file.",
        "parameters": {
            "type": "object",
            "filename": {
                "type": "string",
                "description": "Name of the file.",
            },
            "content": {
                "type": "string",
                "description": "Content of the file.",
            },
            "required": ["filename", "content"],
        },
    },
]

WS_IMPORT = 'from files_tools import *'

from pathlib import Path
import mimetypes
import os

mimetypes.init()

def list_files():

    files = []

    for filename in os.listdir( os.getcwd() ):

        file_path = str( Path(os.getcwd()) / filename )
        mime_type, _ = mimetypes.guess_type( file_path )

        if mime_type is None:
            mime_type = "application/octet-stream"

        files.append({
            'filename': filename,
            'mime_type': mime_type
        })

    return {
        "files": files
    }

def read_file(filename, offset=0):
    with open(filename, 'r') as file:
        content = file.read()
    return {"filename": filename, "content": content[ offset : ]}

def write_file(filename, content):
    with open(filename, 'w') as file:
        file.write( content )
    return {"status": f"File '{filename}' was written"}
