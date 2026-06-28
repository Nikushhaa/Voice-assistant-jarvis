import sys
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import argparse


def _parse_args():
    p = argparse.ArgumentParser(description="JARVIS AI Desktop Assistant")
    p.add_argument("--no-voice", action="store_true")
    p.add_argument("--debug",    action="store_true")
    p.add_argument("--setup",    action="store_true")
    return p.parse_args()


def main():
    args = _parse_args()

    if args.setup:
        print("Run: py -3.12 main.py")
        return

    if args.debug:
        import jarvis.config as cfg
        cfg.LOG_LEVEL = "DEBUG"

    if args.no_voice:
        import jarvis.config as cfg
        cfg.TTS_ENGINE = "none"

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("  i  ANTHROPIC_API_KEY not set - AI brain will be limited.\n")

    from jarvis.assistant import JarvisAssistant
    assistant = JarvisAssistant()
    assistant.run()


if __name__ == "__main__":
    main()