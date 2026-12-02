import json

EDIT_TOOLS = {"edit", "create", "write", "str_replace_editor", "apply_patch", "Edit", "Write"}
SHELL_TOOLS = {"bash", "powershell", "Bash"}
PATH_KEYS = ("path", "filePath", "file_path")


def tool_name(payload: dict) -> str:
    return payload.get("toolName") or payload.get("tool_name") or ""


def tool_args(payload: dict) -> dict:
    args = payload.get("toolArgs", payload.get("tool_input", {}))
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except json.JSONDecodeError:
            return {"command": args}
    return args if isinstance(args, dict) else {}


def edited_path(payload: dict) -> str | None:
    if tool_name(payload) not in EDIT_TOOLS:
        return None
    args = tool_args(payload)
    for key in PATH_KEYS:
        if args.get(key):
            return str(args[key]).replace("\\", "/")
    return None
