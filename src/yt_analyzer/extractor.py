import re
from urllib.parse import urlparse

from pytubefix import YouTube
from pytubefix.exceptions import PytubeFixError

from yt_analyzer.models import VideoMetadata

ALLOWED_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}
CAPTION_PREFERENCE = ("pt", "pt-BR", "a.pt", "en", "a.en")
MAX_CAPTIONS_CHARS = 12_000
MAX_DESCRIPTION_CHARS = 2_000


class VideoExtractionError(Exception):
    """Erro ao validar ou extrair dados de um vídeo do YouTube."""


def validate_youtube_url(url: str) -> str:
    cleaned = url.strip()
    parsed = urlparse(cleaned)
    host = (parsed.hostname or "").lower()
    if parsed.scheme not in {"http", "https"} or host not in ALLOWED_HOSTS:
        raise VideoExtractionError("URL do YouTube inválida ou não permitida.")
    return cleaned


def srt_to_plain_text(srt: str) -> str:
    lines = [
        line.strip()
        for line in srt.splitlines()
        if line.strip() and not line.strip().isdigit() and "-->" not in line
    ]
    return re.sub(r"\s+", " ", " ".join(lines)).strip()


def extract_video_metadata(url: str) -> VideoMetadata:
    valid_url = validate_youtube_url(url)

    try:
        yt = YouTube(valid_url)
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
            url=valid_url,
            title=yt.title or "Título indisponível",
            author=yt.author or "Autor indisponível",
            description=(yt.description or "")[:MAX_DESCRIPTION_CHARS],
            views=yt.views,
            length_seconds=yt.length,
            publish_date=str(yt.publish_date) if yt.publish_date else None,
            captions_text=captions_text,
            captions_truncated=truncated,
        )
    except (PytubeFixError, OSError, ValueError) as exc:
        raise VideoExtractionError(f"Falha ao extrair dados do vídeo: {exc}") from exc
