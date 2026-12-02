import os
import sys

from azure.identity import ClientSecretCredential
from fabric_cicd import FabricWorkspace, publish_all_items

ITEM_TYPES = ["Notebook", "Warehouse"]


def main():
    required = ["AZURE_TENANT_ID", "AZURE_CLIENT_ID", "AZURE_CLIENT_SECRET", "FABRIC_WORKSPACE_ID"]
    missing = [name for name in required if not os.environ.get(name)]
    if missing:
        sys.exit(f"Missing environment variables: {', '.join(missing)}")

    credential = ClientSecretCredential(
        tenant_id=os.environ["AZURE_TENANT_ID"],
        client_id=os.environ["AZURE_CLIENT_ID"],
        client_secret=os.environ["AZURE_CLIENT_SECRET"],
    )
    workspace = FabricWorkspace(
        workspace_id=os.environ["FABRIC_WORKSPACE_ID"],
        environment=os.environ.get("FABRIC_ENVIRONMENT", "test"),
        repository_directory=os.environ.get("FABRIC_REPOSITORY_DIRECTORY", "fabric"),
        item_type_in_scope=ITEM_TYPES,
        token_credential=credential,
    )
    publish_all_items(workspace)


if __name__ == "__main__":
    main()
