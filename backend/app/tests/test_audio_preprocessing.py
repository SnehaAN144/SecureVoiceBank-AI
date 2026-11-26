import numpy as np

from app.audio.preprocessing import preprocess_audio

def create_audio_data(
    waveform: np.ndarray,
    sample_rate: int
) -> dict:

    return {
        "waveform": waveform,
        "sample_rate": sample_rate,
        "num_channels": waveform.shape[1],
        "num_samples": waveform.shape[0],
        "duration_seconds": waveform.shape[0] / sample_rate,
        "peak_amplitude": float(np.max(np.abs(waveform))),
        "rms_amplitude": float(
            np.sqrt(np.mean(np.square(waveform)))
        ),
    }

def test_mono_16khz_audio():

    waveform = np.zeros(
        (16000, 1),
        dtype=np.float32
    )

    audio_data = create_audio_data(
        waveform,
        16000
    )

    result = preprocess_audio(audio_data)

    assert result["sample_rate"] == 16000
    assert result["num_channels"] == 1
    assert result["num_samples"] == 16000
    assert result["duration_seconds"] == 1.0
    assert result["preprocessing_applied"] is True

def test_stereo_converted_to_mono():

    waveform = np.zeros(
        (16000, 2),
        dtype=np.float32
    )

    waveform[:, 0] = 0.5
    waveform[:, 1] = 0.3

    audio_data = create_audio_data(
        waveform,
        16000
    )

    result = preprocess_audio(audio_data)

    assert result["num_channels"] == 1

    # Averaging 0.5 and 0.3 should produce 0.4
    
    assert np.isclose(np.mean(result["waveform"]), 0.4, atol=1e-6)

def test_44100hz_resampled_to_16000hz():

    sample_rate = 44100

    waveform = np.zeros(
        (44100, 1),
        dtype=np.float32
    )

    audio_data = create_audio_data(
        waveform,
        sample_rate
    )

    result = preprocess_audio(audio_data)

    assert result["original_sample_rate"] == 44100
    assert result["sample_rate"] == 16000
    assert result["num_channels"] == 1
    assert result["num_samples"] == 16000
    assert result["duration_seconds"] == 1.0

def test_48000hz_resampled_to_16000hz():

    sample_rate = 48000

    waveform = np.zeros(
        (48000, 1),
        dtype=np.float32
    )

    audio_data = create_audio_data(
        waveform,
        sample_rate
    )

    result = preprocess_audio(audio_data)

    assert result["original_sample_rate"] == 48000
    assert result["sample_rate"] == 16000
    assert result["num_samples"] == 16000

def test_output_dtype_is_float32():

    waveform = np.zeros(
        (16000, 2),
        dtype=np.float64
    )

    audio_data = create_audio_data(
        waveform,
        16000
    )

    result = preprocess_audio(audio_data)

    assert result["waveform"].dtype == np.float32