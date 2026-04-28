"""OpenAI-compatible TTS handler that calls /v1/audio/speech."""
from __future__ import annotations

import io
import logging
import wave

import numpy as np
from openai import OpenAI
from rich.console import Console

from baseHandler import BaseHandler
from cancel_scope import CancelScope
from pipeline_messages import AUDIO_RESPONSE_DONE, EndOfResponse, TTSInput

console = Console()
logger = logging.getLogger(__name__)


class OpenApiTTSHandler(BaseHandler[TTSInput | EndOfResponse]):
    """Calls an OpenAI-compatible /v1/audio/speech endpoint for TTS."""

    def setup(
        self,
        should_listen,
        model_name: str = "kokoro-v1",
        base_url: str = "http://localhost:8101/v1",
        api_key: str = "dummy",
        voice: str = "af_heart",
        blocksize: int = 512,
        gen_kwargs: dict | None = None,
        cancel_scope: CancelScope | None = None,
    ):
        self.should_listen = should_listen
        self.model_name = model_name
        self.voice = voice
        self.blocksize = blocksize
        self.cancel_scope = cancel_scope
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        logger.info(f"OpenApiTTSHandler: model={model_name}, url={base_url}")

    def _decode_wav(self, audio_bytes: bytes) -> tuple[np.ndarray, int]:
        """Decode WAV bytes to float32 numpy array, return (audio, sample_rate)."""
        buf = io.BytesIO(audio_bytes)
        with wave.open(buf, "rb") as wf:
            sample_rate = wf.getframerate()
            n_frames = wf.getnframes()
            raw = wf.readframes(n_frames)
        audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        return audio, sample_rate

    def _resample_to_16k(self, audio: np.ndarray, sample_rate: int) -> np.ndarray:
        """Resample mono audio to 16kHz without adding scipy dependency."""
        if sample_rate == 16000 or audio.size == 0:
            return audio
        src_x = np.linspace(0.0, 1.0, num=audio.size, endpoint=False)
        dst_size = max(1, int(round(audio.size * 16000.0 / sample_rate)))
        dst_x = np.linspace(0.0, 1.0, num=dst_size, endpoint=False)
        return np.interp(dst_x, src_x, audio).astype(np.float32)

    def process(self, tts_input: TTSInput | EndOfResponse):
        if isinstance(tts_input, EndOfResponse):
            yield AUDIO_RESPONSE_DONE
            return

        runtime_config = tts_input.runtime_config
        text = tts_input.text

        if not text.strip():
            if not runtime_config:
                self.should_listen.set()
            return

        console.print(f"[green]ASSISTANT: {text}")

        try:
            response = self.client.audio.speech.create(
                model=self.model_name,
                input=text,
                voice=self.voice,
                response_format="wav",
            )
            audio_bytes = response.content
        except Exception as exc:
            logger.error(f"TTS API call failed: {exc}")
            if not runtime_config:
                self.should_listen.set()
            return

        try:
            audio, sample_rate = self._decode_wav(audio_bytes)
        except Exception as exc:
            logger.error(f"Failed to decode TTS WAV response: {exc}")
            if not runtime_config:
                self.should_listen.set()
            return

        audio = self._resample_to_16k(audio, sample_rate)
        audio_int16 = (audio * 32767).astype(np.int16)

        gen = self.cancel_scope.generation if self.cancel_scope else None
        for i in range(0, len(audio_int16), self.blocksize):
            if gen is not None and self.cancel_scope.is_stale(gen):
                logger.info("TTS generation cancelled (interruption)")
                return
            chunk = audio_int16[i : i + self.blocksize]
            if len(chunk) < self.blocksize:
                chunk = np.pad(chunk, (0, self.blocksize - len(chunk)))
            yield chunk

        if not runtime_config:
            self.should_listen.set()
