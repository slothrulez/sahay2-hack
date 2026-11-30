from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from sahay.config import Settings
from sahay.main import create_app


class FakeResponses:
    def __init__(self, response=None, error: Exception | None = None):
        self.response = response or SimpleNamespace(
            output_text="Here is a short answer.",
            output=[],
        )
        self.error = error
        self.calls: list[dict] = []

    async def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error is not None:
            raise self.error
        return self.response


class FakeOpenAI:
    def __init__(self, responses: FakeResponses):
        self.responses = responses
        self.closed = False

    async def close(self):
        self.closed = True


@pytest.fixture
def settings() -> Settings:
    return Settings(
        openai_api_key="test-openai-key",
        sarvam_tool_token="test-sarvam-token",
        environment="test",
    )


@pytest.fixture
def responses() -> FakeResponses:
    return FakeResponses()


@pytest.fixture
def client(settings, responses):
    app = create_app(settings, FakeOpenAI(responses))
    with TestClient(app) as test_client:
        yield test_client
