import json
import subprocess
import sys
from pathlib import Path

from hooks.payload import edited_path


def lint(path: str) -> str | None:
    if not path.endswith(".py") or not Path(path).exists():
        return None
    result = subprocess.run(
        ["ruff", "check", "--fix", "--force-exclude", "--quiet", path], capture_output=True, text=True
    )
    if result.returncode == 0:
        return None
    return f"ruff still reports problems in {path} after your edit. Fix them first:\n{result.stdout[:2000]}"


def main() -> None:
    path = edited_path(json.load(sys.stdin))
    message = lint(path) if path else None
    if message:
        print(json.dumps({"additionalContext": message}))


if __name__ == "__main__":
    main()
