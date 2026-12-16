from pathlib import Path
from uuid import uuid4

from app.core.config import settings
from app.modules.colis.exceptions import InvalidProofFile

# Check the real file bytes ("magic numbers"), not only the name or the Content-Type.
SIGNATURES = {
    b"\xff\xd8\xff": ".jpg",
    b"\x89PNG\r\n\x1a\n": ".png",
    b"%PDF-": ".pdf",
}


def detect_extension(content: bytes) -> str:
    for magic, ext in SIGNATURES.items():
        if content.startswith(magic):
            return ext
    raise InvalidProofFile("only JPEG, PNG or PDF files are accepted")


def validate_proof(content: bytes) -> str:
    if not content:
        raise InvalidProofFile("the file is empty")
    max_bytes = settings.MAX_PROOF_SIZE_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise InvalidProofFile(f"the file is larger than {settings.MAX_PROOF_SIZE_MB} MB")
    return detect_extension(content)


def save_proof(colis_id: int, content: bytes) -> str:
    ext = validate_proof(content)
    folder = Path(settings.UPLOAD_DIR) / str(colis_id)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{uuid4().hex}{ext}"
    path.write_bytes(content)
    return path.as_posix()


def delete_file(path: str | None) -> None:
    if path:
        Path(path).unlink(missing_ok=True)
