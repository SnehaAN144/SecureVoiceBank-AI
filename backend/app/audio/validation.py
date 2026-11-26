from pathlib import Path

from fastapi import HTTPException, UploadFile


ALLOWED_EXTENSIONS = {".wav"}

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


async def validate_audio_upload(file: UploadFile) -> dict:
    """
    Validate an uploaded audio file before processing.

    Validates:
    - Filename
    - File extension
    - File size
    - Empty file

    Returns file metadata when validation succeeds.
    """

    # 1. Check whether filename exists
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is missing."
        )

    # 2. Extract and validate file extension
    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported format. Only WAV files are supported."
        )

    # 3. Read at most the maximum size + 1 byte
    contents = await file.read(MAX_FILE_SIZE + 1)

    # 4. Reject empty files
    if len(contents) == 0:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    # 5. Reject oversized files
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the maximum allowed size of 20 MB."
        )

    # 6. Reset file pointer for future processing
    await file.seek(0)

    file_size = len(contents)

    return {
        "filename": file.filename,
        "extension": extension,
        "file_size_bytes": file_size,
        "file_size_mb": round(file_size / (1024 * 1024), 2),
        "is_valid": True,
    }