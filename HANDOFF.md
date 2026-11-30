# SAHAY AI 2.0 — Handoff

Updated: 2026-11-30 (Asia/Kolkata)
Project: `D:\Projects\sahay2`

## Current state

- FastAPI backend is running locally on `127.0.0.1:8000` (process ID 11500).
- A free Cloudflare Quick Tunnel is running (process ID 12092): `https://moscow-experiments-renewal-intense.trycloudflare.com`. The URL is temporary and changes after the process stops.
- The owner reports that an Indian Sarvam phone number is rented. The number is not yet confirmed on an inbound deployment.
- `.env` contains configured OpenAI, Sarvam, and `SARVAM_TOOL_TOKEN` values. Never display or commit their values. `.env` is ignored by Git and Docker.
- `README.md` and `config/sarvam-agent-setup.md` describe architecture and setup.

## Verification completed this session

- OpenAI Responses: live request succeeded directly and through the authenticated FastAPI answer route.
- Sarvam Model API: authenticated `GET https://api.sarvam.ai/v2/models` returned HTTP 200 with 16 models.
- Public tunnel: `/health/live` returned HTTP 200; `/api/v1/answer` without a bearer token returned HTTP 401.
- `.venv\Scripts\python.exe -m pytest -q`: **29 passed**.
- `docker compose config --quiet`: exit code 0.
- Sarvam docs confirm Voice Agents support automatic language detection, code-mixed conversation, and English plus 11 Indian languages. No Sarvam voice or phone call was made in this session.

## Remaining blockers

- `SARVAM_ORG_ID` and `SARVAM_WORKSPACE_ID` are missing from `.env`. The user has been asked for these nonsecret identifiers and to confirm the configured Sarvam key is also a Voice Agents workspace key.
- The Sarvam browser/MCP connection was unavailable in this session, so the agent, HTTP tool secret, committed version, and inbound deployment were not created. The rented number is not yet verified as callable.
- Docker Desktop is installed but `com.docker.service` is stopped. Starting it was denied by Windows permissions, and `docker compose up --build -d` could not reach the Docker engine. No container startup was verified.
- A real call, live multilingual voice behavior, and barge-in were not tested. Those provider operations may spend credits.

## Continue

1. Keep `.env` private. If the configured Sarvam key is not a Voice Agents workspace API key, use the Sarvam dashboard to create one; do not paste it into chat.
2. Add the nonsecret org/workspace IDs to `.env`. Use Sarvam's workspace APIs or hosted MCP to configure the agent from `config/sarvam-agent-setup.md`, create the authenticated HTTP tool, commit the agent, and deploy the rented number inbound. Enter `SARVAM_TOOL_TOKEN` only in the masked Bearer-secret field.
3. The current tool URL is `https://moscow-experiments-renewal-intense.trycloudflare.com/api/v1/answer`. If the tunnel stops, run `cloudflared tunnel --url http://127.0.0.1:8000` and update the Sarvam tool to the new URL.
4. Start Docker Desktop's service from an elevated PowerShell window, then run `docker compose up --build -d` and check `http://localhost:8000/health/live`.
