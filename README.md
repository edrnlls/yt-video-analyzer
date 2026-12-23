# yt-video-analyzer

CLI que analisa vídeos do YouTube (título, legendas e metadados) com Claude e gera resumo, tópicos, insights e conclusão.

## Instalação

    python -m venv .venv && source .venv/bin/activate
    pip install -e ".[dev]"
    cp .env.example .env   # coloque sua ANTHROPIC_API_KEY

## Uso

    yt-analyzer --url "https://youtu.be/ID_DO_VIDEO"
    yt-analyzer --url "https://youtu.be/ID_DO_VIDEO" --json

## Desenvolvimento

    ruff check . && mypy src tests && pytest