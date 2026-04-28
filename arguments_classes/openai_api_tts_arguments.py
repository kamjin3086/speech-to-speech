from dataclasses import dataclass, field


@dataclass
class OpenApiTTSHandlerArguments:
    openai_tts_model_name: str = field(
        default="kokoro-v1",
        metadata={"help": "TTS model name for the OpenAI-compatible API."},
    )
    openai_tts_base_url: str = field(
        default="http://localhost:8101/v1",
        metadata={"help": "Base URL for the OpenAI-compatible TTS (Kokoro) API."},
    )
    openai_tts_api_key: str = field(
        default="dummy",
        metadata={"help": "API key for the TTS service."},
    )
    openai_tts_voice: str = field(
        default="af_heart",
        metadata={"help": "Voice name for TTS synthesis (e.g. 'af_heart', 'bm_fable')."},
    )
    openai_tts_blocksize: int = field(
        default=512,
        metadata={"help": "Audio chunk size in samples for streaming output. Default is 512."},
    )
