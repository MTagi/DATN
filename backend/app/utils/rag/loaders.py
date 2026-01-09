import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

import docx
from pypdf import PdfReader


@dataclass
class Document:
    id: str
    path: Path
    name: str
    text: str


def _hash_path(path: Path) -> str:
    return hashlib.sha1(str(path).encode("utf-8")).hexdigest()


def _read_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _read_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages)


def _read_docx(path: Path) -> str:
    doc = docx.Document(str(path))
    paragraphs = [p.text for p in doc.paragraphs]
    return "\n".join(paragraphs)


def read_document(path: Path) -> Document:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        text = _read_text_file(path)
    elif suffix == ".pdf":
        text = _read_pdf(path)
    elif suffix == ".docx":
        text = _read_docx(path)
    else:
        raise ValueError(f"Unsupported file type for {path}")

    return Document(id=_hash_path(path), path=path, name=path.name, text=text)


def path_to_id(path: Path) -> str:
    return _hash_path(path)


def load_documents(source_dir: Path) -> List[Document]:
    files: Iterable[Path] = sorted(
        p for p in source_dir.rglob("*") if p.is_file() and p.suffix.lower() in {".txt", ".md", ".pdf", ".docx"}
    )
    docs = [read_document(path) for path in files]
    if not docs:
        raise FileNotFoundError(f"No supported documents found in {source_dir}")
    return docs
