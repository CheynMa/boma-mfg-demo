import argparse
import json
import uuid
from pathlib import Path

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json"


def platform(display_name: str, item_type: str) -> dict:
    return {
        "$schema": SCHEMA,
        "metadata": {"type": item_type, "displayName": display_name},
        "config": {"version": "2.0", "logicalId": str(uuid.uuid4())},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a .platform file with a new logicalId for a Fabric item.")
    parser.add_argument("name", help="item name, e.g. nb_silver_inventory")
    parser.add_argument("--type", default="Notebook", dest="item_type", help="Fabric item type, default Notebook")
    parser.add_argument("--root", default="fabric", help="folder that holds the Fabric items, default fabric")
    args = parser.parse_args()
    target = Path(args.root) / f"{args.name}.{args.item_type}" / ".platform"
    if target.exists():
        raise SystemExit(f"{target} already exists: an existing item keeps its logicalId")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(platform(args.name, args.item_type), indent=2) + "\n", encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
