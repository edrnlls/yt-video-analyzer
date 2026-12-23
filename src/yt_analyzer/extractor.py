import html
import math
import re
from typing import SupportsIndex, SupportsInt
from urllib.parse import parse_qs, urlparse

from pytubefix import YouTube
from pytubefix.exceptions import PytubeFixError

from yt_analyzer.models import VideoMetadata

ALLOWED_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}
PATH_PREFIXES = {"shorts", "live", "embed", "v"}
VIDEO_ID_RE = re.compile(r"[A-Za-z0-9_-]{11}")
TAG_RE = re.compile(r"<[^>]+>")
INVALID_URL_MSG = "URL do YouTube inválida ou não permitida."

CAPTION_PREFERENCE = ("pt", "pt-BR", "a.pt", "en", "a.en")
MAX_CAPTIONS_CHARS = 12_000
MAX_DESCRIPTION_CHARS = 2_000


class VideoExtractionError(Exception):
    """Erro ao validar ou extrair dados de um vídeo do YouTube."""


def _safe_non_negative_int(value: object) -> int | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, int):
        return value if value >= 0 else None
    if isinstance(value, float):
        if not math.isfinite(value):
            return None
        return int(value) if value >= 0 else None
    if isinstance(value, (str, bytes, bytearray)):
        try:
            parsed = int(value)
        except (ValueError, TypeError, OverflowError):
            return None
        return parsed if parsed >= 0 else None
    if isinstance(value, SupportsInt):
        try:
            parsed = int(value)
        except (ValueError, TypeError, OverflowError):
            return None
        return parsed if parsed >= 0 else None
    if isinstance(value, SupportsIndex):
        try:
            parsed = int(value)
        except (ValueError, TypeError, OverflowError):
            return None
        return parsed if parsed >= 0 else None
    return None


def extract_video_id(url: str) -> str:
    try:
        parsed = urlparse(url.strip())
        host = (parsed.hostname or "").lower()
        has_credentials = bool(parsed.username or parsed.password)
    except ValueError as exc:
        raise VideoExtractionError(INVALID_URL_MSG) from exc

    if parsed.scheme not in {"http", "https"} or host not in ALLOWED_HOSTS or has_credentials:
        raise VideoExtractionError(INVALID_URL_MSG)

    segments = [s for s in parsed.path.split("/") if s]
    candidate: str | None = None
    if host == "youtu.be":
        candidate = segments[0] if segments else None
    elif segments == ["watch"]:
        values = parse_qs(parsed.query).get("v")
        candidate = values[0] if values else None
    elif len(segments) == 2 and segments[0] in PATH_PREFIXES:
        candidate = segments[1]

    if candidate is None or not VIDEO_ID_RE.fullmatch(candidate):
        raise VideoExtractionError(INVALID_URL_MSG)
    return candidate


def validate_youtube_url(url: str) -> tuple[str, str]:
    """Retorna (url_canonica, video_id)."""
    video_id = extract_video_id(url)
    return f"https://www.youtube.com/watch?v={video_id}", video_id


def srt_to_plain_text(srt: str) -> str:
    chunks: list[str] = []
    for block in re.split(r"\n\s*\n", srt.replace("\r\n", "\n").strip()):
        lines = [line.strip() for line in block.splitlines()]
        timing = next((i for i, line in enumerate(lines) if "-->" in line), None)
        if timing is None:  # cabeçalho (WEBVTT) ou bloco sem fala
            continue
        chunks.extend(lines[timing + 1 :])
    text = html.unescape(TAG_RE.sub("", " ".join(chunks)))
    return re.sub(r"\s+", " ", text).strip()


def extract_video_metadata(url: str) -> VideoMetadata:
    canonical_url, video_id = validate_youtube_url(url)

    try:
        yt = YouTube(canonical_url)
        captions_raw = ""
        for code in CAPTION_PREFERENCE:
            caption = yt.captions.get(code)
            if caption is not None:
                captions_raw = srt_to_plain_text(caption.generate_srt_captions())
                break

        truncated = len(captions_raw) > MAX_CAPTIONS_CHARS
        captions_text = (
            captions_raw[:MAX_CAPTIONS_CHARS] if captions_raw else "Legendas indisponíveis"
        )

        return VideoMetadata(
            url=canonical_url,
            video_id=video_id,
            title=yt.title or "Título indisponível",
            author=yt.author or "Autor indisponível",
            description=(yt.description or "")[:MAX_DESCRIPTION_CHARS],
            views=_safe_non_negative_int(yt.views),
            length_seconds=_safe_non_negative_int(yt.length),
            publish_date=str(yt.publish_date) if yt.publish_date else None,
            captions_text=captions_text,
            captions_truncated=truncated,
        )
    except (PytubeFixError, OSError, ValueError) as exc:
        raise VideoExtractionError(f"Falha ao extrair dados do vídeo: {exc}") from exc