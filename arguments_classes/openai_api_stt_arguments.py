from dataclasses import dataclass, field


@dataclass
class OpenApiSTTHandlerArguments:
    openai_stt_model_name: str = field(
        default="whisper-large-v3-turbo",
        metadata={"help": "STT model name for the OpenAI-compatible API."},
    )
    openai_stt_base_url: str = field(
        default="http://localhost:8101/v1",
        metadata={"help": "Base URL for the OpenAI-compatible STT (Whisper) API."},
    )
    openai_stt_api_key: str = field(
        default="dummy",
        metadata={"help": "API key for the STT service."},
    )
    openai_stt_language: str = field(
        default="en",
        metadata={"help": "Language hint for transcription (e.g. 'en', 'zh'). Use 'auto' for no hint."},
    )
