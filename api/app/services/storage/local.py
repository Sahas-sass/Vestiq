"""Local-disk file storage. Files live under UPLOAD_DIR/<tenant_id>/<uuid><ext>."""

import hashlib
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

from app.core.config import settings

CHUNK_SIZE = 1024 * 1024


class UploadTooLargeError(Exception):
    pass


@dataclass(frozen=True)
class StoredFile:
    storage_path: str  # relative to UPLOAD_DIR
    sha256: str
    size_bytes: int


def _root() -> Path:
    return Path(settings.upload_dir).resolve()


def resolve_path(storage_path: str) -> Path:
    return _root() / storage_path


def save_upload(src: BinaryIO, tenant_id: uuid.UUID, filename: str, max_bytes: int) -> StoredFile:
    """Stream src to disk while hashing it. Removes the partial file if it is too large."""
    ext = Path(filename).suffix.lower()[:10]
    rel = Path(str(tenant_id)) / f"{uuid.uuid4().hex}{ext}"
    dest = _root() / rel
    dest.parent.mkdir(parents=True, exist_ok=True)

    digest = hashlib.sha256()
    size = 0
    try:
        with dest.open("wb") as out:
            while chunk := src.read(CHUNK_SIZE):
                size += len(chunk)
                if size > max_bytes:
                    raise UploadTooLargeError
                digest.update(chunk)
                out.write(chunk)
    except BaseException:
        dest.unlink(missing_ok=True)
        raise

    return StoredFile(storage_path=rel.as_posix(), sha256=digest.hexdigest(), size_bytes=size)
