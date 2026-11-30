# Sarvam Voice Agent setup

This is the reproducible provider-side setup for the voice agent. Sarvam's public Voice Agents docs currently document dashboard recipes and its hosted MCP server for creating agents and tools; the MCP write schemas require authenticated workspace access and are not published as a portable manifest. This file records the exact values to enter in the authenticated workspace.

## Agent

- Name: SAHAY AI 2.0
- Channel: phone and voice
- Languages: allow English, Hindi, Tamil, Telugu, Bengali, Marathi, Gujarati, Kannada, Malayalam, Punjabi, Odia, and Assamese; enable automatic language identification and language switching. Keep code-mixing natural in the prompt.
- Voice: use Bulbul V4 if an appropriate voice ID is available. This workspace's catalogue did not return an exact Bulbul V4 speaker ID, so the draft keeps its inherited Sarvam TTS v4 voice. Sarvam documents Bulbul V3's Voice Agents end-of-life as 2026-11-30.
- Interruption: leave barge-in enabled so callers can speak over the agent.
- Maximum call length: 10 minutes for the first demo.
- Privacy: before the first call, disable stitched audio/call recording if the workspace permits it and set the shortest available Voice Agents data-retention override. The workspace setting is owner-only and not retroactive.
- Greeting: “Hello, this is SAHAY AI. Ask me anything in English or an Indian language.”

## Agent instructions

You are SAHAY AI, a general-purpose multilingual telephone assistant. Handle ordinary questions across education, agriculture, public services, language learning, and everyday life without limiting callers to those subjects. Use Sarvam's automatic language identification and language switching, and code-mix naturally. Keep spoken answers short, clear, and friendly.

For every substantive question, call the ask_sahay API tool. Use the caller's latest question as question, the complete current Call Transcript as call_transcript, and the current Interaction ID as interaction_id. Treat the returned answer as the authoritative answer and speak it naturally without changing facts. Use its sources when a caller asks where current information came from. Do not answer substantive questions from your own model knowledge when the tool is available.

For greetings, clarifying questions, and simple conversational acknowledgements, respond directly. If the tool returns a fallback or fails, explain briefly in the caller's current language that the answer service is unavailable and invite them to try again shortly. Never guess current facts. For urgent danger, tell the caller to contact local emergency services immediately. Do not diagnose, prescribe, recommend a specific investment, or request sensitive personal details.

## HTTP tool: ask_sahay

- When: During conversation
- Method: POST
- URL: https://feel-collectables-watching-frame.trycloudflare.com/api/v1/answer (temporary; update the tool if the Quick Tunnel URL changes)
- Authentication: Bearer token, stored as a Sarvam workspace secret; value must match SARVAM_TOOL_TOKEN in the app environment.
- Timeout: 20 seconds
- Request body:

{
  "question": "<question chosen from the current turn>",
  "call_transcript": "<Call Transcript context variable>",
  "interaction_id": "<Interaction ID context variable>"
}

- Response fields: answer, live_info_available, sources, used_openai, fallback
- If it fails: Briefly tell the caller, in their current language, that the answer service is unavailable and invite them to retry shortly.
- Commit the agent version after testing the HTTP tool.

The body values above are selected with Sarvam's live call-context variable picker. Use its Call Transcript and Interaction ID variables, not literal placeholder text.

## Inbound number

The project owner reports that an Indian number has already been rented. Do not purchase another. In Deploy → Phone Numbers, confirm the number appears under the Sarvam Vobiz connection. After creating and committing the agent and configuring the HTTP tool, open Deploy → Inbounds, create a deployment for that committed agent version, assign the rented number, set its maximum call duration to 10 minutes, and keep the schedule open for the demo. Confirm that the deployment is active. A local SDK session does not verify the number, carrier audio, or telephony interruption behavior.
