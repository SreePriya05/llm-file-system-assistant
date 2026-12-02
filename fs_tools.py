"""Read, list, write, and search local resume files."""

import re
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import BadZipFile

from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from docx.table import Table
from lxml.etree import XMLSyntaxError
from pypdf import PdfReader
from pypdf.errors import PdfReadError

RESUME_EXTENSIONS = frozenset({".txt", ".pdf", ".docx"})
CONTEXT_CHARS = 40


def _failure(error: Exception | str) -> dict:
    return {"success": False, "error": str(error) or type(error).__name__}


def _metadata(path: Path) -> dict:
    stat = path.stat()
    return {
        "name": path.name,
        "path": str(path),
        "extension": path.suffix.lower(),
        "size_bytes": stat.st_size,
        "modified_at": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(),
    }


def _docx_text(path: Path) -> str:
    lines = []
    for block in Document(path).iter_inner_content():
        if isinstance(block, Table):
            lines.extend("\t".join(cell.text for cell in row.cells) for row in block.rows)
        else:
            lines.append(block.text)
    return "\n".join(lines)


def read_file(filepath: str) -> dict:
    """Return extracted text and metadata or a structured error."""
    try:
        path = Path(filepath)
        extension = path.suffix.lower()
        if extension not in RESUME_EXTENSIONS:
            return _failure(f"Unsupported resume extension: {extension or '(none)'}")
        metadata = _metadata(path)
        if extension == ".txt":
            content = path.read_text(encoding="utf-8-sig")
        elif extension == ".pdf":
            with path.open("rb") as stream:
                reader = PdfReader(stream)
                if reader.is_encrypted:
                    return _failure("Encrypted PDFs are unsupported.")
                content = "\n".join(page.extract_text() or "" for page in reader.pages)
            if not content.strip():
                return _failure("No extractable PDF text. A scanned resume may require OCR.")
        else:
            content = _docx_text(path)
        return {"success": True, "content": content, "metadata": metadata}
    except (OSError, ValueError, PdfReadError, PackageNotFoundError,
            BadZipFile, XMLSyntaxError, KeyError) as error:
        return _failure(error)


def list_files(directory: str, extension: str | None = None) -> list[dict]:
    """List immediate files in name order. An inaccessible directory raises OSError."""
    suffix = f".{extension.strip().lower().lstrip('.')}" if extension else None
    return [
        _metadata(path)
        for path in sorted(Path(directory).iterdir(), key=lambda path: path.name)
        if path.is_file() and (suffix is None or path.suffix.lower() == suffix)
    ]


def write_file(filepath: str, content: str) -> dict:
    """Write UTF-8 text, creating parent directories and replacing the file atomically."""
    temp_path = None
    try:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as stream:
            temp_path = Path(stream.name)
            stream.write(content)
        temp_path.replace(path)
        return {"success": True, "metadata": _metadata(path)}
    except (OSError, ValueError) as error:
        return _failure(error)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def search_in_file(filepath: str, keyword: str) -> dict:
    """Find literal case-insensitive matches with offsets and surrounding text."""
    if not keyword.strip():
        return _failure("Keyword must contain a non-whitespace character.")
    result = read_file(filepath)
    if not result["success"]:
        return result

    content = result["content"]
    matches = []
    for match in re.finditer(re.escape(keyword), content, re.IGNORECASE):
        start, end = match.span()
        matches.append({
            "start": start,
            "end": end,
            "text": match.group(),
            "context": content[max(0, start - CONTEXT_CHARS):end + CONTEXT_CHARS],
        })
    return {
        "success": True,
        "metadata": result["metadata"],
        "keyword": keyword,
        "count": len(matches),
        "matches": matches,
    }
