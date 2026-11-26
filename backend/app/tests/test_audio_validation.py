import asyncio
from io import BytesIO

import pytest
from fastapi import HTTPException, UploadFile

from app.audio.validation import validate_audio_upload


def create_upload_file(
    filename: str,
    content: bytes
) -> UploadFile:
    return UploadFile(
        filename=filename,
        file=BytesIO(content)
    )


def test_valid_wav_file():
    file = create_upload_file(
        "sample.wav",
        b"fake audio data"
    )

    result = asyncio.run(validate_audio_upload(file))

    assert result["filename"] == "sample.wav"
    assert result["extension"] == ".wav"
    assert result["is_valid"] is True
    assert result["file_size_bytes"] == len(b"fake audio data")


def test_empty_file_rejected():
    file = create_upload_file(
        "empty.wav",
        b""
    )

    with pytest.raises(HTTPException) as exc:
        asyncio.run(validate_audio_upload(file))

    assert exc.value.status_code == 400


def test_unsupported_file_rejected():
    file = create_upload_file(
        "sample.mp3",
        b"audio data"
    )

    with pytest.raises(HTTPException) as exc:
        asyncio.run(validate_audio_upload(file))

    assert exc.value.status_code == 400


def test_oversized_file_rejected():
    oversized_content = b"a" * (20 * 1024 * 1024 + 1)

    file = create_upload_file(
        "large.wav",
        oversized_content
    )

    with pytest.raises(HTTPException) as exc:
        asyncio.run(validate_audio_upload(file))

    assert exc.value.status_code == 413