from math import gcd

import numpy as np
from scipy.signal import resample_poly

TARGET_SAMPLE_RATE = 16000

def preprocess_audio(audio_data: dict) -> dict:
    """
    Convert loaded audio into a standardized format.

    Processing:
    1. Convert stereo to mono
    2. Resample to 16 kHz
    3. Ensure float32 format
    4. Calculate processed audio metadata
    """

    waveform = audio_data["waveform"]

    original_sample_rate = audio_data["sample_rate"]
    original_channels = audio_data["num_channels"]

    # Ensure float32 format
    waveform = waveform.astype(np.float32)

    # Step 1: Convert multi-channel audio to mono
    if waveform.ndim == 2:

        mono_waveform = np.mean(
            waveform,
            axis=1
        ).astype(np.float32)

    else:
        mono_waveform = waveform.astype(np.float32)

    # Step 2: Resample to target sample rate
    if original_sample_rate != TARGET_SAMPLE_RATE:

        divisor = gcd(
            original_sample_rate,
            TARGET_SAMPLE_RATE
        )

        up = TARGET_SAMPLE_RATE // divisor
        down = original_sample_rate // divisor

        processed_waveform = resample_poly(
            mono_waveform,
            up,
            down
        ).astype(np.float32)

    else:
        processed_waveform = mono_waveform

    # Step 3: Calculate processed metadata
    processed_num_samples = len(processed_waveform)

    processed_duration = (
        processed_num_samples / TARGET_SAMPLE_RATE
    )

    # Step 4: Calculate processed statistics
    if processed_num_samples > 0:

        peak_amplitude = float(
            np.max(np.abs(processed_waveform))
        )

        rms_amplitude = float(
            np.sqrt(
                np.mean(
                    np.square(processed_waveform)
                )
            )
        )

    else:
        peak_amplitude = 0.0
        rms_amplitude = 0.0

    return {
        "waveform": processed_waveform,
        "sample_rate": TARGET_SAMPLE_RATE,
        "num_channels": 1,
        "num_samples": processed_num_samples,
        "duration_seconds": round(
            processed_duration,
            3
        ),
        "original_sample_rate": original_sample_rate,
        "original_channels": original_channels,
        "peak_amplitude": round(
            peak_amplitude,
            6
        ),
        "rms_amplitude": round(
            rms_amplitude,
            6
        ),
        "preprocessing_applied": True,
    }