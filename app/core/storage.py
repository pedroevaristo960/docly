"""
Armazenamento de ficheiros em disco, uma pasta por empresa.

`storage_path` também pode ser escrito pelo cliente (POST /documents), por isso
nunca é usado sem confirmar que fica dentro da pasta da empresa dona do documento.
"""
import asyncio
import logging
import uuid
from pathlib import Path

from fastapi import UploadFile

from app.core.config import get_settings
from app.core.errors import BadRequestError, NotFoundError, PayloadTooLargeError, UnsupportedFileError

logger = logging.getLogger(__name__)

EXTENSIONS = {
    "application/pdf": ".pdf",
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/gif": ".gif",
    "image/webp": ".webp",
}


def detect_mime_type(content: bytes) -> str:
    """Tipo real do ficheiro, pela assinatura (o Content-Type do cliente não é fiável)."""
    if content.startswith(b"%PDF-"):
        return "application/pdf"
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if content.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if content.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif"
    if content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return "image/webp"
    raise UnsupportedFileError("Formato não suportado. Usa PDF, JPG, PNG, WebP ou GIF")


def check_content(content: bytes) -> str:
    """Valida tamanho e formato; devolve o tipo MIME."""
    settings = get_settings()
    if not content:
        raise BadRequestError("Ficheiro vazio")
    if len(content) > settings.max_upload_bytes:
        raise PayloadTooLargeError(f"O ficheiro excede o limite de {settings.MAX_UPLOAD_MB} MB")
    return detect_mime_type(content)


async def read_upload(file: UploadFile) -> tuple[bytes, str]:
    content = await file.read(get_settings().max_upload_bytes + 1)
    return content, check_content(content)


def _root() -> Path:
    return Path(get_settings().STORAGE_PATH).resolve()


def _resolve(path: str, company_id: int) -> Path | None:
    company_dir = _root() / str(company_id)
    try:
        full = (_root() / path).resolve()
    except (OSError, ValueError):
        return None
    return full if full.is_relative_to(company_dir) and full.is_file() else None


async def save(company_id: int, content: bytes, mime_type: str) -> str:
    relative = f"{company_id}/{uuid.uuid4().hex}{EXTENSIONS[mime_type]}"

    def write() -> None:
        target = _root() / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)

    await asyncio.to_thread(write)
    return relative


def locate(path: str, company_id: int) -> Path:
    full = _resolve(path, company_id)
    if full is None:
        raise NotFoundError("O ficheiro deste documento não está disponível no servidor")
    return full


async def delete(path: str, company_id: int) -> None:
    full = _resolve(path, company_id)
    if full is None:
        return
    try:
        await asyncio.to_thread(full.unlink)
    except OSError as exc:
        logger.warning("Não foi possível apagar o ficheiro %s: %s", full, exc)
