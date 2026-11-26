from io import BytesIO

import numpy as np
import soundfile as sf
from fastapi import HTTPException, UploadFile


async def load_audio_file(file: UploadFile) -> dict:
    """
    Decode an uploaded audio file and extract its waveform.

    Returns:
        waveform
        sample rate
        number of channels
        duration
        sample count
        audio statistics
    """

    try:
        # Read uploaded file contents
        contents = await file.read()

        # Convert file bytes into an in-memory audio stream
        audio_stream = BytesIO(contents)

        # Decode audio using SoundFile
        waveform, sample_rate = sf.read(
            audio_stream,
            dtype="float32",
            always_2d=True
        )

    except (RuntimeError, ValueError, OSError) as exc:
        raise HTTPException(
            status_code=400,
            detail="Unable to decode audio file. The file may be corrupted or invalid."
        ) from exc

    # Number of audio frames
    num_samples = waveform.shape[0]

    # Number of channels
    num_channels = waveform.shape[1]

    # Duration in seconds
    duration_seconds = num_samples / sample_rate

    # Calculate audio statistics
    peak_amplitude = float(np.max(np.abs(waveform)))

    rms_amplitude = float(
        np.sqrt(np.mean(np.square(waveform)))
    )

    # Return audio information
    return {
        "waveform": waveform,
        "sample_rate": int(sample_rate),
        "num_channels": int(num_channels),
        "num_samples": int(num_samples),
        "duration_seconds": round(duration_seconds, 3),
        "peak_amplitude": round(peak_amplitude, 6),
        "rms_amplitude": round(rms_amplitude, 6),
    }