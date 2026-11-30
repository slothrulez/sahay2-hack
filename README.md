# SAHAY AI 2.0

SAHAY AI is a general-purpose multilingual voice assistant designed to answer an ordinary phone call. It aims to make useful AI accessible to people who do not have a smartphone, data plan, app, or strong reading skills.

## Problem and mission

Many people are excluded from digital services because they require a smartphone, reliable internet, an app, or typed English. SAHAY AI lets callers ask everyday questions by voice, in familiar Indian languages, through a phone line.

## Solution

Sarvam Voice Agents provides the managed Indian voice and telephony layer. A Sarvam API tool sends each substantive caller question to this small FastAPI service. The service uses OpenAI Responses for the answer and its built-in web search for questions about changing facts. Sarvam speaks the answer in the call's language.

This is a real external OpenAI integration, but it is not a BYO-model swap inside Sarvam. Sarvam's managed Voice Agents docs say external ASR, LLM, and TTS models are not supported in its real-time stack. The app uses Sarvam's documented HTTP tool integration to make OpenAI the answer engine while Sarvam manages the voice conversation.

## Architecture

~~~mermaid
flowchart LR
    Caller -->|Inbound phone call or local mic| Sarvam
    Sarvam -->|Speech recognition, language detection, turn-taking| Agent
    Agent -->|Question, call transcript, interaction ID| API[SAHAY FastAPI tool]
    API -->|Responses API| OpenAI[OpenAI gpt-5.4-mini]
    OpenAI -->|web_search for current facts| Web[Live web sources]
    Web --> OpenAI
    OpenAI -->|Short answer and source annotations| API
    API --> Agent
    Agent -->|Indic speech, barge-in| Caller
~~~

## End-to-end call flow

1. A caller dials the assigned Indian number, or uses the optional local microphone demo.
2. Sarvam Voice Agents recognizes speech, detects the language, and manages turn-taking and interruption.
3. The agent calls the authenticated ask_sahay HTTP tool with the latest question, the current call transcript, and Sarvam's interaction ID.
4. The FastAPI service removes phone numbers and email addresses from transcript context, checks safety and usage limits, and asks OpenAI Responses for a short answer.
5. For time-sensitive questions, the service requires OpenAI web search. Government, public-service, scheme, and crop-price searches are restricted to official Indian government domains.
6. The service returns the answer and source URLs. Sarvam speaks the answer in the caller's language.

## Implemented features

- General-purpose responses, not a topic-restricted agriculture or government bot.
- Short speech-oriented answers in the caller's language and code-switched style.
- Automatic language detection and Indian-language voice handling delegated to Sarvam's managed agent.
- OpenAI Responses API reasoning on every non-emergency substantive question.
- OpenAI web search for changing information, with citations extracted separately from spoken text.
- Current government, public-service, and crop-price lookups search official Indian government domains.
- Recent call context passed from Sarvam each turn; the backend does not persist conversation history.
- Localized urgent-danger responses plus boundaries for medical and financial questions.
- Bearer-authenticated provider tool endpoint, bounded input size, per-call request limit, concurrency limit, and short upstream timeout.
- No caller audio is accepted or stored by this application. Phone numbers, email addresses, 12-digit ID-like numbers, and explicitly labelled verification codes are redacted before sending caller text to OpenAI.
- JSON logs contain request IDs and operational metadata, not caller text, phone numbers, or credentials.
- Local Sarvam Python SDK microphone demo in scripts/sarvam_demo.py.

## Stack and integrations

- Python 3.12, FastAPI, Pydantic Settings, Uvicorn, and the official OpenAI Python SDK.
- OpenAI Responses with gpt-5.4-mini; web_search is required for detected current-information questions.
- Sarvam Samvaad / Voice Agents for Indian telephony, speech recognition, language detection, interruption, managed call handling, and Bulbul V4 speech synthesis.
- Sarvam's documented HTTP tool connects the managed agent to /api/v1/answer.
- The optional local demo uses the official sarvam-conv-ai-sdk Python client and Sarvam's typed AsyncSamvaadAgent.

## Docker quickstart

Docker Compose is configured to start the API without credentials. Without credentials the liveness endpoint is available and readiness returns 503. The answer route stays closed with 503 until a tool token is set; if the token is set but the OpenAI key is absent, it returns a short fallback.

1. Copy .env.example to .env.
2. Set OPENAI_API_KEY and generate a random SARVAM_TOOL_TOKEN. Use that same token in the Sarvam HTTP tool's masked Bearer-token secret.
3. Start the service:

    docker compose up --build

4. Check liveness:

    curl http://localhost:8000/health/live

For Windows PowerShell, use:

    Invoke-RestMethod http://localhost:8000/health/live

Health endpoints are /health/live and /health/ready. The readiness route checks whether required credentials are configured; it does not spend credits by testing either provider.

## Configuration

Set these values in the private .env file:

| Variable | Required | Purpose |
| --- | --- | --- |
| OPENAI_API_KEY | Yes for answers | OpenAI API credential |
| OPENAI_MODEL | No | Defaults to gpt-5.4-mini |
| OPENAI_TIMEOUT_SECONDS | No | Upstream deadline; defaults to 18 seconds |
| OPENAI_MAX_OUTPUT_TOKENS | No | Caps answer size; defaults to 260 |
| SARVAM_TOOL_TOKEN | Yes for provider calls | Shared Bearer token for the Sarvam API tool |
| SARVAM_API_KEY | Local demo only | Sarvam API credential |
| SARVAM_ORG_ID | Local demo only | Sarvam organization identifier |
| SARVAM_WORKSPACE_ID | Local demo only | Sarvam workspace identifier |
| SARVAM_APP_ID | Local demo only | Committed voice agent identifier |
| MAX_INFLIGHT_REQUESTS | No | Per-process OpenAI concurrency ceiling |
| MAX_REQUESTS_PER_CALL | No | Per-interaction request limit |
| MAX_QUESTION_CHARS | No | Caller question size limit |
| MAX_TRANSCRIPT_CHARS | No | Context size limit |
| REQUEST_QUEUE_WAIT_SECONDS | No | Short wait for an available concurrency slot |

Generate a shared tool token with Python's standard library:

    python -c "import secrets; print(secrets.token_urlsafe(32))"

Keep .env out of version control. Do not put API keys into the browser, source files, or Sarvam's visible agent instructions. Store the tool token in Sarvam's masked workspace secret.

## Sarvam agent and phone setup

Follow config/sarvam-agent-setup.md for the agent prompt, API tool body, language list, settings, and deployment steps. Use Sarvam's live call-context picker for Call Transcript and Interaction ID.

The authenticated Sarvam Voice Agents MCP confirmed the rented number is onboarded on a successful telephony connection. It created draft agent `SAHAY-AI-2--d8ee87b4-f4f7` with English and 11 Indian languages, automatic language identification, code-mixing, barge-in, and a 10-minute call limit. The workspace voice catalogue did not return an exact Bulbul V4 speaker ID, so the draft keeps its inherited Sarvam TTS v4 voice. The protected `ask_sahay` HTTP tool, committed version, and inbound deployment are still pending.

The agent tool should POST to `https://feel-collectables-watching-frame.trycloudflare.com/api/v1/answer`. Store the matching `SARVAM_TOOL_TOKEN` in Sarvam's masked workspace secret field; never put its value in the agent definition, README, or chat. The URL is a free, temporary Cloudflare Quick Tunnel and changes whenever the tunnel process stops. Rented numbers renew every 30 days unless released.

## Local voice demo

The local demo uses Sarvam's Python SDK and an already-created, committed Sarvam agent:

    python -m pip install -r requirements-demo.txt
    python scripts/sarvam_demo.py

It requires the Sarvam API key, organization ID, workspace ID, and agent ID in .env, plus a working microphone and speaker. The demo prints the live transcript to the local terminal. Depending on the Sarvam account and setup, a managed voice session may consume credits. It does not prove that an inbound phone number or carrier audio is working.

## Tests

Run the deterministic mock suite with:

    python -m pip install -r requirements-dev.txt
    python -m pytest -q

The tests use fake OpenAI Responses objects and do not call Sarvam or OpenAI. A mock pass verifies application logic only; it is not a live provider, phone call, or barge-in test.

## Hosting for a short demo

The API needs a public HTTPS URL so Sarvam can reach the HTTP tool. The Compose configuration binds only to 127.0.0.1. For a no-cost trial, Cloudflare Quick Tunnels can expose that local API without a domain or account:

    cloudflared tunnel --url http://localhost:8000

Set the generated HTTPS URL plus /api/v1/answer in the Sarvam tool. Keep the bearer secret enabled. Quick Tunnels are explicitly for development: the URL is temporary, stops when cloudflared exits, has no uptime guarantee, and anyone with the URL can reach the service. The API exposes only health and the authenticated answer route. Keep the Windows machine online for a live demo. A stable hosted service and configured domain are more reliable for a six-day judging window.

The current temporary Cloudflare Quick Tunnel is `https://feel-collectables-watching-frame.trycloudflare.com`. Its public `/health/live` route returned 200 and the valid unauthenticated `/api/v1/answer` request returned 401. The hostname changes when the process stops, and the tunnel has no uptime guarantee. The Compose configuration still binds locally by default.

## Cost and usage

Sarvam's [Voice Agents pricing](https://docs.sarvam.ai/voice-agents/pricing) lists ₹3.50 per agent minute, ₹0.20 per 30-second Sarvam telephony pulse, ₹59 for a phone number per 30 days, and ₹2 per simulated test run. Prices exclude GST. A five-minute call is about ₹17.50 for agent time plus ₹2.00 for ten telephony pulses, before number rental and OpenAI usage. A rented number renews every 30 days until released.

OpenAI lists gpt-5.4-mini at $0.75 per million input tokens and $4.50 per million output tokens. Web search is $10 per 1,000 calls, with search content tokens charged at model rates. Search is required for recognized time-sensitive questions and optional for other turns. Answers are capped; actual costs depend on transcripts, search frequency, and account pricing.

The project owner reports that the phone number is already rented. This session made a read-only Sarvam model-list request and two short OpenAI Responses smoke requests; it did not make a Sarvam voice call or TTS request. No number or plan was purchased in this session. Cloudflare Quick Tunnels do not require an account or domain and are intended for testing and development.

## Privacy, safety, and limitations

- The SAHAY backend keeps no database and does not save audio, transcripts, or answers. Per-call counters are in memory and expire after two hours.
- Phone numbers, email addresses, 12-digit ID-like numbers, and explicitly labelled verification codes in transcript context and the latest question are redacted before sending to OpenAI.
- Responses requests set store=false. OpenAI account data controls still apply.
- Sarvam Voice Agents maintains call records and stitched audio recording is enabled by default. Before a real demo, disable recording if the workspace permits it and set the shortest Voice Agents retention override. The owner-only workspace setting is not retroactive; the application cannot change it.
- Urgent-danger handling is short and cannot provide emergency response. Medical and financial answers are informational and not professional advice.
- Agent configuration for automatic language identification, code-mixing, and English plus 11 Indian languages is saved. A real multilingual phone call, voice quality, and barge-in have not been tested; voice calls incur provider charges.
- In-memory concurrency and usage limits apply to one app process only. A multi-instance deployment needs shared rate-limit storage before production use.
- The Sarvam agent exists as a draft. The masked tool secret, committed version, and inbound deployment have not been provisioned, so the number is not yet callable through SAHAY.

## Current test and delivery status

- Automated mock suite: 29 passed in the previous complete run. A fresh rerun stalled after 10 tests and was stopped without a final result. These tests use provider mocks.
- Live OpenAI smoke checks: Responses succeeded directly and through the authenticated FastAPI answer route.
- Live Sarvam API smoke check: authenticated `GET /v2/models` returned HTTP 200 with 16 models.
- Local Uvicorn and current public HTTPS checks: `/health/live` returned 200; a valid unauthenticated answer request returned 401.
- Sarvam Python SDK 1.1.1 with microphone extras: installed and the documented imports were verified.
- Docker Compose configuration: validated successfully. `docker info` did not return, so container build/start remains unverified.
- Sarvam agent provisioning: draft created and language/call settings saved. HTTP tool, committed version, and inbound deployment are pending the masked secret step.
- A live phone call, multilingual voice quality, and interruption behavior: not verified.

## License

MIT. See LICENSE.

## Official references

- Sarvam Voice Agents overview: https://docs.sarvam.ai/voice-agents/overview
- Sarvam Python voice SDK: https://docs.sarvam.ai/voice-agents/deploy/sdks/python
- Sarvam API tools and live call-context variables: https://docs.sarvam.ai/voice-agents/build/tools/https-tool
- Sarvam model and BYO-model support: https://docs.sarvam.ai/voice-agents/build/models
- Sarvam Bulbul V4 and V3 end-of-life notice: https://docs.sarvam.ai/voice-agents/build/voice-language
- Sarvam interruptions and call limits: https://docs.sarvam.ai/voice-agents/build/conversation-settings
- Sarvam MCP provisioning: https://docs.sarvam.ai/voice-agents/mcp
- Sarvam Voice Agents REST deployments: https://docs.sarvam.ai/voice-agents/api/deployments/create
- Sarvam Voice Agents pricing: https://docs.sarvam.ai/voice-agents/pricing
- Sarvam workspace and product retention settings: https://docs.sarvam.ai/api/platform/faq
- Sarvam call recordings default: https://docs.sarvam.ai/voice-agents/monitor/call-recordings
- Sarvam phone rental and KYC: https://docs.sarvam.ai/voice-agents/deploy/telephony/rent-from-sarvam
- Sarvam current pricing: https://docs.sarvam.ai/voice-agents/pricing
- OpenAI Responses web search: https://developers.openai.com/api/docs/guides/tools-web-search
- OpenAI gpt-5.4-mini and supported tools: https://developers.openai.com/api/docs/models/gpt-5.4-mini
- OpenAI API pricing: https://developers.openai.com/api/docs/pricing
- Cloudflare Quick Tunnels: https://developers.cloudflare.com/tunnel/get-started/quick-tunnels/
