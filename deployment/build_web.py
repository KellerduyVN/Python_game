from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "game"


def main():
    deploy = "--deploy" in sys.argv
    settings = dotenv_values(ROOT / ".env")
    api_url = os.getenv("GAME_API_URL") or settings.get("GAME_API_URL") or "http://127.0.0.1:8001"
    if deploy and not api_url.startswith("https://"):
        raise SystemExit("A public HTTPS GAME_API_URL is required for a deployable build.")
    (GAME / "config.json").write_text(
        '{"api_url":' + __import__("json").dumps(api_url.rstrip("/")) + "}\n", encoding="utf-8")
    environment = os.environ.copy()
    environment["PYTHONUTF8"] = "1"  # pygbag opens UTF-8 Vietnamese source with the Windows locale.
    # This game starts silently, so pygbag's documented no-audio auto-start mode is safe.
    command = [sys.executable, "-m", "pygbag", "--build", "--ume_block=0", str(GAME)]
    result = subprocess.run(command, cwd=ROOT, env=environment)
    if result.returncode:
        raise SystemExit(result.returncode)
    output = GAME / "build" / "web"
    if not (output / "index.html").is_file():
        raise SystemExit(f"pygbag did not produce {output / 'index.html'}")
    print(f"Web build ready: {output}")


if __name__ == "__main__":
    main()
