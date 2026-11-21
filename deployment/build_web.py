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
    api_url = None
    for i, arg in enumerate(sys.argv):
        if arg == "--api-url" and i + 1 < len(sys.argv):
            api_url = sys.argv[i + 1]
            break
    if not api_url:
        settings = dotenv_values(ROOT / ".env")
        api_url = os.getenv("GAME_API_URL") or settings.get("GAME_API_URL") or "https://cyberguard-api-r7cl.onrender.com"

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
    index_file = output / "index.html"
    if not index_file.is_file():
        raise SystemExit(f"pygbag did not produce {index_file}")

    # Inject CYBERGUARD_API_URL into index.html
    html_content = index_file.read_text(encoding="utf-8")
    if "window.CYBERGUARD_API_URL" not in html_content and api_url.startswith("https://"):
        html_content = html_content.replace(
            "// END BLOCK\n",
            f"// END BLOCK\nwindow.CYBERGUARD_API_URL = window.CYBERGUARD_API_URL || \"{api_url.rstrip('/')}\";\n"
        )
        index_file.write_text(html_content, encoding="utf-8")

    print(f"Web build ready: {output} (target API: {api_url})")


if __name__ == "__main__":
    main()
