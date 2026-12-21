"""Local CLI. Network access requires explicit --live and quota configuration."""
import argparse
import json

from .dense import Dense
from .generation import Generator


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--live", choices=["groq", "gemini"])
    args = parser.parse_args()
    try:
        index = Dense()
        hits = index.search(args.question)
        result = Generator(index.key, args.live).answer(args.question, hits) if args.live else hits
        print(json.dumps(result, indent=2))
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(f"Input or local index error ({type(exc).__name__}). Check token limit and snapshot.")


if __name__ == "__main__":
    main()
