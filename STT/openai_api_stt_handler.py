"""OpenAI-compatible STT handler that calls /v1/audio/transcriptions."""
from __future__ import annotations

import io
import logging
import wave
from time import perf_counter

import numpy as np
from openai import OpenAI
from rich.console import Console

from baseHandler import BaseHandler
from pipeline_messages import Transcription, VADAudio

console = Console()
logger = logging.getLogger(__name__)


class OpenApiSTTHandler(BaseHandler[VADAudio]):
    """Calls an OpenAI-compatible /v1/audio/transcriptions endpoint for STT."""

    def setup(
        self,
        model_name: str = "whisper-large-v3-turbo",
        base_url: str = "http://localhost:8101/v1",
        api_key: str = "dummy",
        language: str = "en",
        gen_kwargs: dict | None = None,
    ):
        self.model_name = model_name
        self.language = None if language == "auto" else language
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        logger.info(f"OpenApiSTTHandler: model={model_name}, url={base_url}")

    def _to_wav_bytes(self, audio: np.ndarray) -> io.BytesIO:
        """Convert float32 16kHz mono numpy array to WAV bytes."""
        if audio.dtype != np.int16:
            audio = (audio * 32767).astype(np.int16)
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            wf.writeframes(audio.tobytes())
        buf.seek(0)
        buf.name = "audio.wav"
        return buf

    def process(self, vad_audio: VADAudio):
        logger.debug("Calling OpenAI-compatible STT API...")
        global pipeline_start
        pipeline_start = perf_counter()

        wav_buf = self._to_wav_bytes(vad_audio.audio)
        kwargs = {}
        if self.language:
            kwargs["language"] = self.language

        try:
            response = self.client.audio.transcriptions.create(
                model=self.model_name,
                file=wav_buf,
                response_format="text",
                **kwargs,
            )
            pred_text = (response if isinstance(response, str) else response.text).strip()
        except Exception as exc:
            logger.error(f"STT API call failed: {exc}")
            return

        if pred_text:
            console.print(f"[yellow]USER: {pred_text}")
            yield Transcription(text=pred_text)
        else:
            logger.debug("STT API returned empty text, skipping.")
