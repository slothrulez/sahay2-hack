# SAHAY AI 2.0 — Handoff

Updated: 2026-11-30 (Asia/Kolkata)
Project: `D:\Projects\sahay2`

## Current state

- FastAPI backend is running locally on `127.0.0.1:8000` (current process ID 12160).
- A free Cloudflare Quick Tunnel is running in the current exec session: `https://feel-collectables-watching-frame.trycloudflare.com`. The previous URL expired; the current URL is temporary and changes after the process stops.
- The rented Sarvam number is present on telephony connection `3a792097-cd-6b8f7121-1b1c`, status `connection_successful`. No inbound deployment exists yet.
- `.env` contains configured OpenAI, Sarvam, and `SARVAM_TOOL_TOKEN` values. Never display or commit their values. `.env` is ignored by Git and Docker.
- The Sarvam Voice Agents MCP URL is registered in global Codex config and OAuth login succeeded. This session used the configured MCP through a Codex CLI child session.
- Draft agent `SAHAY-AI-2--d8ee87b4-f4f7` exists with English plus 11 Indian languages, automatic language identification, code-mixing, barge-in, and a 600-second limit. Sarvam's voice catalogue had no exact Bulbul V4 speaker ID; its inherited Sarvam TTS v4 voice remains selected.
- `README.md` and `config/sarvam-agent-setup.md` describe architecture and setup.

## Verification completed this session

- OpenAI Responses: live request succeeded directly and through the authenticated FastAPI answer route.
- Sarvam Model API: authenticated `GET https://api.sarvam.ai/v2/models` returned HTTP 200 with 16 models.
- Public tunnel: `/health/live` returned HTTP 200; `/api/v1/answer` without a bearer token returned HTTP 401.
- Previous complete pytest run: **29 passed**. A fresh rerun stalled after 10 tests and was interrupted without a summary; don't treat the interrupted run as a pass.
- `docker compose config --quiet`: exit code 0. A later `docker info` call did not return.
- Current local health returned 200/204; current public health returned 200 and a valid unauthenticated answer request returned 401.
- Sarvam docs confirm Voice Agents support automatic language detection, code-mixed conversation, and English plus 11 Indian languages. The same language capabilities were saved on the draft. No Sarvam voice or phone call was made.

## Remaining blockers

- The draft agent exists, but the authenticated HTTP tool, committed version, and inbound deployment remain incomplete. Sarvam's MCP instructions require the Bearer credential to be stored as a masked workspace secret and referenced by ID; never send the raw token in the tool definition.
- The rented number is onboarded but is not yet verified as callable through SAHAY. Do not place a paid test call without approval.
- Docker Desktop processes are running but the Docker Engine API did not respond; no container startup is verified. Starting the service previously failed due to Windows permissions.
- A real call, live multilingual voice behavior, and barge-in were not tested. Those provider operations may spend credits.

## Continue

1. Keep `.env` private. The user must approve storing `SARVAM_TOOL_TOKEN` as a masked Sarvam workspace secret for the current tool destination; never paste the value into chat or a visible agent configuration.
2. Create HTTP tool `ask_sahay`: POST to `https://feel-collectables-watching-frame.trycloudflare.com/api/v1/answer`; send `question`, Call Transcript, and Interaction ID; use Bearer auth referencing the masked secret; use a 20-second timeout. Test only if the user approves the provider cost, then commit agent `SAHAY-AI-2--d8ee87b4-f4f7` and configure its 10-minute inbound deployment on the onboarded rented number.
3. If the tunnel stops, run `cloudflared tunnel --url http://127.0.0.1:8000` and update the Sarvam tool to the new HTTPS URL.
4. Start Docker Desktop's service from an elevated PowerShell window, then run `docker compose up --build -d` and check `http://localhost:8000/health/live`.
