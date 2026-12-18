"""Local speech-to-text support for the Streamlit chat interface."""

from __future__ import annotations

import io
import json
import os
import shutil
import wave
import zipfile
from functools import lru_cache
from pathlib import Path
from urllib.request import urlopen

from vosk import KaldiRecognizer, Model

MODEL_NAME = "vosk-model-small-en-us-0.15"
MODEL_URL = f"https://alphacephei.com/vosk/models/{MODEL_NAME}.zip"


class VoiceInputError(RuntimeError):
    """Raised when voice input cannot be prepared or transcribed."""


def _model_directory() -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA")
    cache_root = (
        Path(local_app_data) / "GFCFinancialChatbot"
        if local_app_data
        else Path.home() / ".cache" / "gfc-financial-chatbot"
    )
    model_path = cache_root / MODEL_NAME
    if model_path.is_dir():
        return model_path

    cache_root.mkdir(parents=True, exist_ok=True)
    archive_path = cache_root / f"{MODEL_NAME}.zip"
    try:
        with urlopen(MODEL_URL, timeout=60) as response, archive_path.open("wb") as archive_file:
            shutil.copyfileobj(response, archive_file)

        with zipfile.ZipFile(archive_path) as archive:
            root = cache_root.resolve()
            for entry in archive.infolist():
                target = (cache_root / entry.filename).resolve()
                try:
                    common_path = os.path.commonpath((str(root), str(target)))
                except ValueError as exc:
                    raise VoiceInputError("The speech model archive contains an invalid path.") from exc
                if common_path != str(root):
                    raise VoiceInputError("The speech model archive contains an invalid path.")
            archive.extractall(cache_root)
    except (OSError, zipfile.BadZipFile) as exc:
        raise VoiceInputError(
            "Could not download or unpack the local English speech model. "
            "Check your internet connection and try again."
        ) from exc
    finally:
        if archive_path.exists():
            archive_path.unlink()

    if not model_path.is_dir():
        raise VoiceInputError("The downloaded English speech model is incomplete.")
    return model_path


@lru_cache(maxsize=1)
def _load_model() -> Model:
    try:
        return Model(str(_model_directory()))
    except (OSError, RuntimeError, ValueError) as exc:
        raise VoiceInputError(f"Could not load the local speech model: {exc}") from exc


def transcribe_audio(audio_bytes: bytes) -> str:
    """Transcribe a mono, 16-bit WAV recording using the local Vosk model."""
    if not audio_bytes:
        raise VoiceInputError("The recording is empty.")

    try:
        with wave.open(io.BytesIO(audio_bytes), "rb") as recording:
            if recording.getnchannels() != 1 or recording.getsampwidth() != 2:
                raise VoiceInputError("The recording must be mono, 16-bit WAV audio.")

            recognizer = KaldiRecognizer(_load_model(), recording.getframerate())
            while True:
                frames = recording.readframes(4000)
                if not frames:
                    break
                recognizer.AcceptWaveform(frames)
    except wave.Error as exc:
        raise VoiceInputError("The microphone recording is not a valid WAV file.") from exc

    try:
        return json.loads(recognizer.FinalResult())["text"].strip()
    except (KeyError, json.JSONDecodeError) as exc:
        raise VoiceInputError("Could not read the speech recognition result.") from exc
