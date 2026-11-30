import asyncio
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from sahay.config import Settings
from sahay.main import create_app
from sahay.schemas import AnswerRequest
from sahay.service import AnswerService
from tests.conftest import FakeOpenAI, FakeResponses


def source_response(answer="Latest verified answer."):
    annotation = SimpleNamespace(
        type="url_citation",
        url="https://agmarknet.gov.in/example",
        title="AGMARKNET",
    )
    message = SimpleNamespace(content=[SimpleNamespace(annotations=[annotation])])
    return SimpleNamespace(
        output_text=answer,
        output=[SimpleNamespace(type="web_search_call"), message],
    )


def test_search_result_returns_cited_sources_and_cleans_speech(settings):
    responses = FakeResponses(
        response=source_response(
            "Latest verified answer. [AGMARKNET](https://agmarknet.gov.in/example)"
        )
    )
    service = AnswerService(settings, FakeOpenAI(responses))
    request = AnswerRequest(
        question="What is the latest government crop price today?",
        call_transcript="",
        interaction_id="search-call",
    )
    result = asyncio.run(service.answer(request, "req"))
    assert result.answer == "Latest verified answer. AGMARKNET"
    assert result.live_info_available is True
    assert result.sources[0].title == "AGMARKNET"


def test_fresh_response_without_search_sources_is_not_trusted(settings):
    service = AnswerService(settings, FakeOpenAI(FakeResponses()))
    result = asyncio.run(
        service.answer(
            AnswerRequest(
                question="What is today's government scheme deadline?",
                interaction_id="uncited-call",
            ),
            "req",
        )
    )
    assert result.fallback is True
    assert result.live_info_available is False
    assert "couldn’t verify" in result.answer


def test_provider_failure_has_a_short_graceful_answer(settings):
    class FailedResponses:
        async def create(self, **kwargs):
            raise TimeoutError("test timeout")

    client = type("Client", (), {"responses": FailedResponses()})()
    service = AnswerService(settings, client)
    result = asyncio.run(
        service.answer(
            AnswerRequest(question="How do I learn fractions?", interaction_id="error-call"),
            "req",
        )
    )
    assert result.fallback is True
    assert "try again" in result.answer


def test_per_call_usage_limit_is_applied(settings):
    restricted = settings.model_copy(update={"max_requests_per_call": 1})
    responses = FakeResponses()
    service = AnswerService(restricted, FakeOpenAI(responses))

    async def run():
        request = AnswerRequest(question="Hello", interaction_id="limited-call")
        await service.answer(request, "first")
        return await service.answer(request, "second")

    result = asyncio.run(run())
    assert result.fallback is True
    assert "limit" in result.answer
    assert len(responses.calls) == 1


def test_context_redacts_phone_and_email_before_openai(settings):
    responses = FakeResponses()
    service = AnswerService(settings, FakeOpenAI(responses))
    asyncio.run(
        service.answer(
            AnswerRequest(
                question="What did I ask earlier? Call 98765 43210, OTP 123456, email a@b.in.",
                call_transcript="User: my ID is 1234 5678 9012; call +91 9876543210 or a@b.in",
                interaction_id="privacy-call",
            ),
            "req",
        )
    )
    prompt = responses.calls[0]["input"]
    assert "+91 9876543210" not in prompt
    assert "98765 43210" not in prompt
    assert "1234 5678 9012" not in prompt
    assert "123456" not in prompt
    assert "a@b.in" not in prompt
    assert "[phone number]" in prompt
    assert "[ID number]" in prompt
    assert "[verification code]" in prompt
    assert "[email address]" in prompt


def test_settings_reject_invalid_safeguards():
    with pytest.raises(ValueError):
        Settings(max_inflight_requests=0)


def test_concurrency_limit_returns_fallback_instead_of_queueing(settings):
    settings = settings.model_copy(
        update={"max_inflight_requests": 1, "request_queue_wait_seconds": 0.05}
    )

    class BlockingResponses:
        def __init__(self):
            self.entered = asyncio.Event()
            self.release = asyncio.Event()

        async def create(self, **kwargs):
            self.entered.set()
            await self.release.wait()
            return SimpleNamespace(output_text="Done.", output=[])

    client = type("Client", (), {})()
    client.responses = BlockingResponses()
    service = AnswerService(settings, client)

    async def run():
        first_request = AnswerRequest(question="First", interaction_id="first-call")
        second_request = AnswerRequest(question="Second", interaction_id="second-call")
        first = asyncio.create_task(service.answer(first_request, "first-request"))
        await client.responses.entered.wait()
        second = await service.answer(second_request, "second-request")
        client.responses.release.set()
        return await first, second

    first, second = asyncio.run(run())
    assert first.answer == "Done."
    assert second.fallback is True
    assert "try again" in second.answer


def test_transcript_limit_is_enforced_before_model_call(settings):
    bounded = settings.model_copy(update={"max_transcript_chars": 10})
    responses = FakeResponses()
    app = create_app(bounded, FakeOpenAI(responses))
    with TestClient(app) as client:
        result = client.post(
            "/api/v1/answer",
            headers={"Authorization": "Bearer test-sarvam-token"},
            json={
                "question": "What next?",
                "interaction_id": "bounded-call",
                "call_transcript": "this transcript is longer",
            },
        )
    assert result.status_code == 413
    assert responses.calls == []
