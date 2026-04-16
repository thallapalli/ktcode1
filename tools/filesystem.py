import os
from langchain_core.tools import tool

@tool
def list_files(path: str = "."):
    """Lists files in the given directory."""
    try:
        return os.listdir(path)
    except Exception as e:
        return str(e)

@tool
def read_file(file_path: str):
    """Reads the content of a file."""
    try:
        with open(file_path, "r") as f:
            return f.read()
    except Exception as e:
        return str(e)

@tool
def write_file(file_path: str, content: str):
    """Writes content to a file."""
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w") as f:
            f.write(content)
        return f"Successfully wrote to {file_path}"
    except Exception as e:
        return str(e)
