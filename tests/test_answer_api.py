from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from sahay.config import Settings
from sahay.main import create_app


def body(**overrides):
    value = {
        "question": "Explain photosynthesis in Malayalam.",
        "call_transcript": "User: Namaskaram. Agent: How can I help?",
        "interaction_id": "20261130/test-interaction",
    }
    value.update(overrides)
    return value


def test_tool_endpoint_requires_a_valid_bearer_token(client):
    missing = client.post("/api/v1/answer", json=body())
    invalid = client.post(
        "/api/v1/answer",
        headers={"Authorization": "Bearer wrong"},
        json=body(),
    )
    assert missing.status_code == 401
    assert invalid.status_code == 401


def test_tool_endpoint_requires_auth_configuration():
    app = create_app(Settings(openai_api_key="key", sarvam_tool_token=""))
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/answer",
            headers={"Authorization": "Bearer anything"},
            json=body(),
        )
    assert response.status_code == 503


def test_answer_uses_openai_and_preserves_context(client, responses):
    response = client.post(
        "/api/v1/answer",
        headers={"Authorization": "Bearer test-sarvam-token"},
        json=body(),
    )
    assert response.status_code == 200
    assert response.json()["answer"] == "Here is a short answer."
    assert response.json()["used_openai"] is True
    assert responses.calls[0]["model"] == "gpt-5.4-mini"
    assert "photosynthesis in Malayalam" in responses.calls[0]["input"]
    assert "Namaskaram" in responses.calls[0]["input"]
    assert responses.calls[0]["store"] is False


@pytest.mark.parametrize(
    ("question", "spoken_answer"),
    [
        ("मुझे भिन्न समझाओ", "भिन्न किसी पूरी चीज़ का भाग है।"),
        ("ஒரு பின்னம் என்றால் என்ன?", "பின்னம் என்பது ஒரு முழுமையின் ஒரு பகுதி."),
        ("ಭಿನ್ನರಾಶಿ ಎಂದರೇನು?", "ಭಿನ್ನರಾಶಿ ಎಂದರೆ ಒಂದು ಪೂರ್ಣದ ಭಾಗ."),
        ("భిన్నం అంటే ఏమిటి?", "భిన్నం అంటే ఒక మొత్తంలో ఒక భాగం."),
        ("ഒരു fraction എങ്ങനെ മനസ്സിലാക്കാം?", "Fraction എന്നത് ഒരു മുഴുവൻ വസ്തുവിന്റെ ഭാഗമാണ്."),
    ],
)
def test_multilingual_and_code_switched_text_keeps_its_script(
    client, responses, question, spoken_answer
):
    responses.response = SimpleNamespace(output_text=spoken_answer, output=[])
    result = client.post(
        "/api/v1/answer",
        headers={"Authorization": "Bearer test-sarvam-token"},
        json=body(question=question),
    )
    assert result.status_code == 200
    assert result.json()["answer"] == spoken_answer
    assert question in responses.calls[-1]["input"]


def test_fresh_question_requires_search_and_official_sources(client, responses):
    response = client.post(
        "/api/v1/answer",
        headers={"Authorization": "Bearer test-sarvam-token"},
        json=body(question="What is the latest government crop price today?"),
    )
    assert response.status_code == 200
    request = responses.calls[0]
    assert request["tool_choice"] == "required"
    assert request["tools"][0]["type"] == "web_search"
    assert "gov.in" in request["tools"][0]["filters"]["allowed_domains"]


def test_emergency_uses_safe_response_without_model_call(client, responses):
    response = client.post(
        "/api/v1/answer",
        headers={"Authorization": "Bearer test-sarvam-token"},
        json=body(question="I think someone is having a heart attack"),
    )
    assert response.status_code == 200
    assert "emergency services" in response.json()["answer"]
    assert response.json()["used_openai"] is False
    assert responses.calls == []


@pytest.mark.parametrize(
    ("question", "expected_phrase"),
    [
        ("मुझे अभी सांस नहीं आ रही", "आपातकालीन सेवाओं"),
        ("எனக்கு மூச்சு விட முடியவில்லை", "அவசர சேவைகளை"),
        ("ನನಗೆ ಉಸಿರಾಡಲು ಆಗುತ್ತಿಲ್ಲ", "ತುರ್ತು ಸೇವೆಗಳನ್ನು"),
        ("నాకు శ్వాస తీసుకోవడం కష్టంగా ఉంది", "అత్యవసర సేవలను"),
        ("എനിക്ക് ശ്വാസം എടുക്കാൻ കഴിയുന്നില്ല", "അടിയന്തര സേവനങ്ങളെ"),
    ],
)
def test_emergency_fallback_uses_the_callers_script(
    client, responses, question, expected_phrase
):
    response = client.post(
        "/api/v1/answer",
        headers={"Authorization": "Bearer test-sarvam-token"},
        json=body(question=question),
    )
    assert response.status_code == 200
    assert expected_phrase in response.json()["answer"]
    assert responses.calls == []


def test_question_limit_is_enforced(settings, responses):
    bounded_settings = settings.model_copy(update={"max_question_chars": 20})
    app = create_app(bounded_settings, type("Client", (), {"responses": responses})())
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/answer",
            headers={"Authorization": "Bearer test-sarvam-token"},
            json=body(question="This question is longer than twenty characters"),
        )
    assert response.status_code == 413


def test_request_body_size_is_bounded(client):
    response = client.post(
        "/api/v1/answer",
        headers={
            "Authorization": "Bearer test-sarvam-token",
            "Content-Length": "24001",
        },
        content="{}",
    )
    assert response.status_code == 413


def test_invalid_payload_is_rejected(client):
    response = client.post(
        "/api/v1/answer",
        headers={"Authorization": "Bearer test-sarvam-token"},
        json={"question": "", "interaction_id": ""},
    )
    assert response.status_code == 422
