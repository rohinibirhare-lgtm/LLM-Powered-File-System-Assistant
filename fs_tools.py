from pathlib import Path
from datetime import datetime
from typing import Optional
import os

from pypdf import PdfReader
from docx import Document

BASE_DIR = Path(__file__).resolve().parent
RESUME_DIR = BASE_DIR / "files"
OUTPUT_DIR = BASE_DIR / "output"

def read_file(filepath: str) -> dict:
    """
        1. Read resume files (PDF, TXT, DOCX)
        2. Extract text content
        3. Return structured response with content and metadata
        4. Handle errors gracefully
    """
    try:
        path = Path(filepath)

        if not path.exists():
            return {
                "success": False,
                "error": f"File not found: {filepath}"
            }
        if not path.is_file():
            return {
                "success": False,
                "error": f"Path is not a file: {filepath}"
            }

        extension = path.suffix.lower()

        if extension == ".txt":
            content = path.read_text(
                encoding="utf-8",
                errors="replace"
            )
        elif extension == ".pdf":
            reader = PdfReader(str(path))

            pages = []

            for page in reader.pages:
                text = page.extract_text() or ""
                pages.append(text)

            content = "\n".join(pages)

        elif extension == ".docx":
            document = Document(str(path))

            paragraphs = [
                paragraph.text
                for paragraph in document.paragraphs
            ]

            content = "\n".join(paragraphs)

        else:
            return {
                "success": False,
                "error": f"Unupported file type: {extension}"
            }

        stat = path.stat()

        return {
            "success": True,
            "content": content,
            "metadata": {
                "name": path.name,
                "path": str(path),
                "extension": extension,
                "size_bytes": stat.st_size,
                "modified_date": datetime.fromtimestamp(
                    stat.st_mtime
                ).isoformat()
            }
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

def list_files(directory: str, extension: Optional[str] = None) -> list:
    """
        1. List all files in a directory
        2. Filter by extension (e.g., .pdf, .txt)
        3. Return file metadata (name, size, modified date)
    """

    try:
        path = Path(directory)

        if not path.exists():
            return [{
                "success": False,
                "error": f"Directory not found: {directory}"
            }]

        if not path.is_dir():
            return [{
                "success": False,
                "error": f"Not a directory: {directory}"
            }]

        if extension:
            extension = extension.lower()

            if not extension.startswith("."):
                extension = "." + extension

        files = []

        for file in path.iterdir():

            if not file.is_file():
                continue

            if extension and file.suffix.lower() != extension:
                continue

            stat = file.stat()

            files.append({
                "name": file.name,
                "path": str(file),
                "extension": file.suffix.lower(),
                "size_bytes": stat.st_size,
                "modified_date": datetime.fromtimestamp(
                    stat.st_mtime
                ).isoformat()
            })

        return files

    except Exception as e:
        return [{
            "success": False,
            "error": str(e)
        }]

def write_file(filepath: str, content: str) -> dict:
    """
        1. Write content to file
        2. Create directories if needed
        3. Return success/failure status
    """

    try:
        path = Path(filepath)

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        path.write_text(
            content,
            encoding="utf-8"
        )

        return {
            "success": True,
            "path": str(path),
            "message": "File written successfully"
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

def search_in_file(filepath: str, keyword: str) -> dict:
    """
        1. Search for keywords in file content
        2. Return matches with context (surrounding text)
        3. Case-insensitive search
    """

    try:
        result = read_file(filepath)

        if not result.get("success"):
            return result

        content = result["content"]

        if not keyword:
            return {
                "success": False,
                "error": "Keyord cannot be empty"
            }

        content_lower = content.lower()
        keyword_lower = keyword.lower()

        matches = []

        start = 0

        while True:

            index = content_lower.find(
                keyword_lower,
                start
            )

            if index == -1:
                break

            context_start = max(
                0,
                index - 100
            )

            context_end = min(
                len(content),
                index + len(keyword) + 100
            )

            context = content[
                context_start:context_end
            ]

            matches.append({
                "position": index,
                "context": context
            })

            start = index + len(keyword)

        return {
            "success": True,
            "filepath": filepath,
            "keyword": keyword,
            "match_count": len(matches),
            "matches": matches
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }
