"""
Application entry point.

Usage:
    python main.py                  # Start the API server
    python main.py --adk-web        # Launch ADK Developer UI (for testing agents)
    python main.py --seed-db        # Seed AlloyDB knowledge base
"""

import argparse
import asyncio
import logging
import os
import sys

# Load .env BEFORE any google.adk / google.genai / aiplatform imports
from dotenv import load_dotenv
load_dotenv()

# Force ADK to use Gemini API key mode — skips Vertex AI / ADC credential lookup
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "0")

_api_key = os.environ.get("GOOGLE_API_KEY", "")
if not _api_key or _api_key == "your-gemini-api-key-here":
    print(
        "\n[FarmSense] WARNING: GOOGLE_API_KEY not set.\n"
        "  Get a free key at https://aistudio.google.com/app/apikey\n"
        "  Then add it to your .env file as: GOOGLE_API_KEY=your-key\n"
    )

import uvicorn

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="FarmSense AI — APAC Agricultural Assistant")
    parser.add_argument("--adk-web", action="store_true", help="Launch ADK Developer UI")
    parser.add_argument("--seed-db", action="store_true", help="Seed AlloyDB knowledge base")
    parser.add_argument("--host", default="0.0.0.0", help="API server host")
    parser.add_argument("--port", type=int, default=8000, help="API server port")
    return parser.parse_args()


async def seed_database() -> None:
    from database.seed_data import main as seed_main
    await seed_main()


def start_adk_web() -> None:
    """Launch ADK Developer UI for interactive agent testing."""
    import subprocess
    logger.info("Starting ADK Developer UI at http://localhost:8080 ...")
    subprocess.run(
        ["adk", "web", "--agent", "agents.root_agent:root_agent"],
        check=True,
    )


def start_api_server(host: str, port: int) -> None:
    logger.info(f"Starting FarmSense AI API server at http://{host}:{port}")
    uvicorn.run(
        "api.app:app",
        host=host,
        port=port,
        reload=False,
        log_level="info",
    )


if __name__ == "__main__":
    args = parse_args()

    if args.seed_db:
        asyncio.run(seed_database())
    elif args.adk_web:
        start_adk_web()
    else:
        start_api_server(args.host, args.port)
