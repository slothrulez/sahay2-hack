from pydantic import BaseModel, ConfigDict, Field


class AnswerRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="ignore")

    question: str = Field(min_length=1, max_length=5000)
    call_transcript: str = Field(default="", max_length=20000)
    interaction_id: str = Field(min_length=1, max_length=128)


class Source(BaseModel):
    title: str
    url: str


class AnswerResponse(BaseModel):
    answer: str
    live_info_available: bool
    sources: list[Source] = Field(default_factory=list)
    used_openai: bool
    fallback: bool = False
