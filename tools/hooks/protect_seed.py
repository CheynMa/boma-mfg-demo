import json
import sys

from hooks.payload import SHELL_TOOLS, edited_path, tool_args, tool_name

PROTECTED = "data/seed/"
WRITING_COMMANDS = ("rm ", "mv ", "cp ", "sed -i", "tee ", "truncate ", ">", "Remove-Item", "Set-Content", "Out-File")
REASON = (
    "data/seed/ holds the source files as the source systems deliver them. "
    "Never change them: fix the problem in Bronze or Silver."
)


def decide(payload: dict) -> dict | None:
    path = edited_path(payload)
    if path and PROTECTED in path:
        return {"permissionDecision": "deny", "permissionDecisionReason": REASON}
    if tool_name(payload) in SHELL_TOOLS:
        command = str(tool_args(payload).get("command", "")).replace("\\", "/")
        if PROTECTED in command and any(token in command for token in WRITING_COMMANDS):
            return {"permissionDecision": "deny", "permissionDecisionReason": REASON}
    return None


def main() -> None:
    decision = decide(json.load(sys.stdin))
    if decision:
        print(json.dumps(decision))


if __name__ == "__main__":
    main()
