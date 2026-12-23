import argparse
import logging
import sys

from yt_analyzer.analyzer import VideoAnalysisError, analyze_video
from yt_analyzer.extractor import VideoExtractionError

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="yt-analyzer",
        description="Extrai e resume vídeos do YouTube em formato estruturado.",
    )
    parser.add_argument("--url", required=True, help="URL do vídeo do YouTube.")
    parser.add_argument("--model", default=None, help="Modelo Claude a utilizar.")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Imprime o resultado em JSON válido.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        result = analyze_video(args.url, model=args.model)
    except (VideoExtractionError, VideoAnalysisError, RuntimeError, ValueError) as exc:
        logger.debug("Detalhes técnicos da falha", exc_info=exc)
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(result.model_dump_json(indent=2))
    else:
        print(f"Título: {result.title}")
        print(f"Autor: {result.author}")
        print(f"\nResumo:\n{result.summary}")
        print("\nPrincipais tópicos:")
        for topic in result.key_topics:
            print(f"- {topic}")
        print("\nInsights:")
        for insight in result.insights:
            print(f"- {insight}")
        if result.conclusion:
            print(f"\nConclusão:\n{result.conclusion}")
        print(f"\nPopularidade:\n{result.popularity_assessment}")
        if result.captions_truncated:
            print("\nAviso: legendas truncadas por limite de caracteres.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())