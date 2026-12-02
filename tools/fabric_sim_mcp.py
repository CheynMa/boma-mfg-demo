import json
import os
import uuid
from datetime import UTC, datetime
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

WORKSPACE = "boma-mfg-dev"
ITEMS = {
    "lh_bronze": ("Lakehouse", "bronze"),
    "lh_silver": ("Lakehouse", "silver"),
    "wh_gold": ("Warehouse", "gold"),
}
NAMESPACE = "dbo"
ONELAKE = "https://onelake.dfs.fabric.microsoft.com"


def local_root() -> Path:
    default = Path(__file__).resolve().parent.parent / ".local"
    return Path(os.environ.get("BOMA_LOCAL_ROOT", default))


def fake_id(*parts: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "boma-sim/" + "/".join(parts)))


def resolve_workspace(workspace: str) -> None:
    if workspace not in (WORKSPACE, fake_id(WORKSPACE)):
        raise ValueError(f"Workspace '{workspace}' not found. Available: {WORKSPACE}")


def resolve_item(item: str) -> str:
    for name in ITEMS:
        if item in (name, f"{name}.{ITEMS[name][0]}", fake_id(WORKSPACE, name)):
            return name
    raise ValueError(f"Item '{item}' not found in {WORKSPACE}. Available: {', '.join(ITEMS)}")


def table_dirs(item: str) -> list[Path]:
    base = local_root() / ITEMS[item][1]
    if not base.exists():
        return []
    return sorted(p for p in base.iterdir() if (p / "_delta_log").is_dir())


def read_log(table: Path) -> tuple[dict, dict, int]:
    metadata: dict = {}
    files: dict = {}
    last_ts = 0
    for entry in sorted((table / "_delta_log").glob("*.json")):
        for line in entry.read_text().splitlines():
            if not line.strip():
                continue
            action = json.loads(line)
            if "metaData" in action:
                metadata = action["metaData"]
            if "add" in action:
                files[action["add"]["path"]] = action["add"].get("size", 0)
            if "remove" in action:
                files.pop(action["remove"]["path"], None)
            if "commitInfo" in action:
                last_ts = max(last_ts, action["commitInfo"].get("timestamp", 0))
    return metadata, files, last_ts


def columns_of(metadata: dict) -> list[dict]:
    schema = json.loads(metadata.get("schemaString", '{"fields": []}'))
    return [
        {"name": f["name"], "type": f["type"] if isinstance(f["type"], str) else f["type"]["type"],
         "nullable": f.get("nullable", True)}
        for f in schema["fields"]
    ]


def list_workspaces() -> dict:
    return {"workspaces": [{"id": fake_id(WORKSPACE), "displayName": WORKSPACE, "type": "Workspace"}]}


def list_items(workspace: str) -> dict:
    resolve_workspace(workspace)
    return {"items": [
        {"id": fake_id(WORKSPACE, name), "displayName": name, "type": kind, "workspaceId": fake_id(WORKSPACE)}
        for name, (kind, _) in ITEMS.items()
    ]}


def list_table_namespaces(workspace: str, item: str) -> dict:
    resolve_workspace(workspace)
    resolve_item(item)
    return {"namespaces": [{"name": NAMESPACE}]}


def list_tables(workspace: str, item: str, namespace: str = NAMESPACE) -> dict:
    resolve_workspace(workspace)
    name = resolve_item(item)
    if namespace != NAMESPACE:
        raise ValueError(f"Namespace '{namespace}' not found. Available: {NAMESPACE}")
    tables = table_dirs(name)
    if not tables:
        return {"tables": [], "message": "No tables found. Run 'make run-local' first."}
    return {"tables": [{"name": t.name, "namespace": NAMESPACE, "format": "delta"} for t in tables]}


def get_table(workspace: str, item: str, table: str, namespace: str = NAMESPACE) -> dict:
    resolve_workspace(workspace)
    name = resolve_item(item)
    if namespace != NAMESPACE:
        raise ValueError(f"Namespace '{namespace}' not found. Available: {NAMESPACE}")
    match = next((t for t in table_dirs(name) if t.name == table), None)
    if match is None:
        raise ValueError(f"Table '{table}' not found in {name}.{NAMESPACE}. Run 'make run-local' first.")
    metadata, files, last_ts = read_log(match)
    kind = ITEMS[name][0]
    return {
        "name": table,
        "namespace": NAMESPACE,
        "format": "delta",
        "location": f"{ONELAKE}/{WORKSPACE}/{name}.{kind}/Tables/{NAMESPACE}/{table}",
        "columns": columns_of(metadata),
        "partitionColumns": metadata.get("partitionColumns", []),
        "numFiles": len(files),
        "sizeInBytes": sum(files.values()),
        "lastModified": datetime.fromtimestamp(last_ts / 1000, UTC).isoformat() if last_ts else None,
    }


def build_server() -> MCPServer:
    server = MCPServer(
        name="fabric-sim",
        title="Fabric MCP (simulation)",
        instructions=(
            "Training simulation of the OneLake tools of the Microsoft Fabric MCP Server. "
            f"Workspace '{WORKSPACE}' maps to the local Delta tables from 'make run-local'. Read-only."
        ),
    )
    read_only = ToolAnnotations(readOnlyHint=True)
    server.tool(name="onelake_list-workspaces", description="Lists available Microsoft Fabric workspaces.",
                annotations=read_only)(list_workspaces)
    server.tool(name="onelake_list-items", description="Lists workspace items with high-level metadata.",
                annotations=read_only)(list_items)
    server.tool(name="onelake_list-table-namespaces",
                description="Lists table namespaces (schemas) exposed through the table API.",
                annotations=read_only)(list_table_namespaces)
    server.tool(name="onelake_list-tables", description="Lists tables published within a namespace.",
                annotations=read_only)(list_tables)
    server.tool(name="onelake_get-table", description="Retrieves the definition for a specific table.",
                annotations=read_only)(get_table)
    return server


if __name__ == "__main__":
    build_server().run("stdio")
