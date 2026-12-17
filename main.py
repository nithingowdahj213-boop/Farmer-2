"""Entrypoint for the AI-Powered Farmer Distress Prediction and Support System."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.cli_chat import run_cli
from src.server import run_server


def main() -> None:
    parser = argparse.ArgumentParser(
        description="KisanSahay — AI-Powered Farmer Distress Prediction and Support Chatbot"
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Run the interactive terminal chatbot instead of the web server.",
    )
    parser.add_argument("--host", default="0.0.0.0", help="Host interface for web server.")
    parser.add_argument("--port", type=int, default=8500, help="Port for web server.")
    args = parser.parse_args()

    if args.cli:
        run_cli()
    else:
        run_server(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
