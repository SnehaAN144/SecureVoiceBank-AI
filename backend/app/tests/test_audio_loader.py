import asyncio
from io import BytesIO

import numpy as np
import pytest
import soundfile as sf
from fastapi import HTTPException, UploadFile

from app.audio.loader import load_audio_file


def create_wav_upload(
    waveform: np.ndarray,
    sample_rate: int,
    filename: str = "test.wav"
) -> UploadFile:

    audio_buffer = BytesIO()

    sf.write(
        audio_buffer,
        waveform,
        sample_rate,
        format="WAV"
    )

    audio_buffer.seek(0)

    return UploadFile(
        filename=filename,
        file=audio_buffer
    )


def test_load_mono_audio():

    sample_rate = 16000

    waveform = np.zeros(
        (16000,),
        dtype=np.float32
    )

    file = create_wav_upload(
        waveform,
        sample_rate
    )

    result = asyncio.run(
        load_audio_file(file)
    )

    assert result["sample_rate"] == 16000
    assert result["num_channels"] == 1
    assert result["num_samples"] == 16000
    assert result["duration_seconds"] == 1.0


def test_load_stereo_audio():

    sample_rate = 44100

    waveform = np.zeros(
        (44100, 2),
        dtype=np.float32
    )

    file = create_wav_upload(
        waveform,
        sample_rate
    )

    result = asyncio.run(
        load_audio_file(file)
    )

    assert result["sample_rate"] == 44100
    assert result["num_channels"] == 2
    assert result["num_samples"] == 44100
    assert result["duration_seconds"] == 1.0


def test_audio_statistics():

    sample_rate = 16000

    waveform = np.full(
        (16000,),
        0.5,
        dtype=np.float32
    )

    file = create_wav_upload(
        waveform,
        sample_rate
    )

    result = asyncio.run(
        load_audio_file(file)
    )

    assert result["peak_amplitude"] == pytest.approx(0.5, abs=0.01)
    assert result["rms_amplitude"] == pytest.approx(0.5, abs=0.01)


def test_corrupted_audio_rejected():

    file = UploadFile(
        filename="corrupted.wav",
        file=BytesIO(b"this is not a valid audio file")
    )

    with pytest.raises(HTTPException) as exc:

        asyncio.run(
            load_audio_file(file)
        )

    assert exc.value.status_code == 400