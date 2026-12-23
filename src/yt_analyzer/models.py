from pydantic import BaseModel, ConfigDict, Field


class VideoMetadata(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    url: str = Field(min_length=1)
    video_id: str = Field(min_length=11, max_length=11)
    title: str = Field(default="Título indisponível", min_length=1)
    author: str = Field(default="Autor indisponível", min_length=1)
    description: str = ""
    views: int | None = Field(default=None, ge=0)
    length_seconds: int | None = Field(default=None, ge=0)
    publish_date: str | None = None
    captions_text: str = "Legendas indisponíveis"
    captions_truncated: bool = False


class VideoAnalysis(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1)
    author: str = Field(min_length=1)
    summary: str = Field(min_length=1)
    key_topics: list[str] = Field(default_factory=list)
    insights: list[str] = Field(default_factory=list)
    conclusion: str | None = None
    popularity_assessment: str = Field(min_length=1)
    captions_truncated: bool = False