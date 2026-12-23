from pydantic import BaseModel, Field


class VideoMetadata(BaseModel):
    url: str
    title: str
    author: str
    description: str = ""
    views: int | None = None
    length_seconds: int | None = None
    publish_date: str | None = None
    captions_text: str = "Legendas indisponíveis"
    captions_truncated: bool = False


class VideoAnalysis(BaseModel):
    title: str
    author: str
    summary: str
    key_topics: list[str] = Field(default_factory=list)
    insights: list[str] = Field(default_factory=list)
    conclusion: str | None = None
    popularity_assessment: str
    captions_truncated: bool = False
