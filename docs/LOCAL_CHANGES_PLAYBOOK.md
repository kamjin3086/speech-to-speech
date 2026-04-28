# Local Changes Playbook (Upstream Sync Safe)

## Objective
Keep local custom capability while minimizing conflict risk when syncing upstream.

## Local-only Functional Targets
1. ASR uses OpenAI-compatible API endpoint.
2. TTS uses OpenAI-compatible API endpoint.
3. LLM uses OpenAI-compatible API endpoint.
4. NLTK data is downloaded via deterministic script at build time.

## Minimal-Intrusive Strategy
1. Keep base pipeline behavior intact.
2. Put API customization in additive entrypoint (`s2s_pipeline_openapi.py`).
3. Keep deployment profile isolated (`docker-compose-api.yaml`).
4. Avoid patching unrelated upstream files.

## Local Delta Map
1. Added OpenAPI STT/TTS handlers and argument classes.
2. Added API profile compose file and AMD Dockerfile.
3. Added deterministic NLTK setup script.
4. Added env template for team deployment.

## Conflict Handling SOP
1. `git fetch upstream` and create a temporary merge branch.
2. First keep upstream version for base pipeline files.
3. Re-apply only additive local files:
   - `s2s_pipeline_openapi.py`
   - `docker-compose-api.yaml`
   - `STT/openai_api_stt_handler.py`
   - `TTS/openai_api_tts_handler.py`
   - `arguments_classes/openai_api_stt_arguments.py`
   - `arguments_classes/openai_api_tts_arguments.py`
   - `scripts/ensure_nltk_data.py`
4. Run smoke checks:
   - container build + up
   - websocket connect + text turn (`hi`)
   - verify `response.done`

## Operational Commands
Build and start:
`docker compose -f docker-compose-api.yaml up -d --build`

Check logs:
`docker compose -f docker-compose-api.yaml logs --tail=200 pipeline`

Stop:
`docker compose -f docker-compose-api.yaml down`

## Verification Checklist
1. Port `12345` is listening.
2. WebSocket handshake works at `/v1/realtime`.
3. Text turn returns response event sequence.
4. No NLTK runtime lookup error appears in logs.

## Notes
If upstream introduces native OpenAPI STT/TTS providers later, prefer upstream implementation and retire local additive files gradually.
