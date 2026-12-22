# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "requests",
# ]
# ///

"""
Bulk-stack Immich duplicate groups and dismiss them from the Review Duplicates queue.

Fetches all duplicate clusters via GET /duplicates, orders each group with Immich's
suggestedKeepAssetIds first (making the highest-quality asset the stack cover),
creates a timeline stack via POST /stacks, and unlinks the duplicate group via
DELETE /duplicates/{id}.

Required API Key Scopes:
  - duplicate.read
  - duplicate.delete
  - stack.create

Environment Variables:
  IMMICH_STACK__IMMICH_URL     (required) Base API URL, e.g. http://immich:2283/api
  IMMICH_STACK__API_KEY        (required) Immich API key
  IMMICH_STACK__DRY_RUN        (optional) "true" (default) to preview, "false" to apply
  IMMICH_STACK__LIMIT          (optional) Max number of groups to process (default: all)
  IMMICH_STACK__SLEEP_SECONDS  (optional) Delay between iterations in seconds (default: 0.05)

Example:
  IMMICH_STACK__IMMICH_URL="http://localhost:2283/api" \
  IMMICH_STACK__API_KEY="your_key" \
  IMMICH_STACK__DRY_RUN="false" \
  IMMICH_STACK__LIMIT="5" \
  uv run stack_dupes.py
"""

import os
import sys
import time
import requests


def get_required_env(name: str) -> str:
    val = os.getenv(name)
    if not val:
        print(f"Error: Missing required environment variable {name}", file=sys.stderr)
        sys.exit(1)
    return val


IMMICH_URL = get_required_env("IMMICH_STACK__IMMICH_URL").rstrip("/")
API_KEY = get_required_env("IMMICH_STACK__API_KEY")
DRY_RUN = os.getenv("IMMICH_STACK__DRY_RUN", "true").lower() in ("1", "true", "yes")
SLEEP_SECONDS = float(os.getenv("IMMICH_STACK__SLEEP_SECONDS", "0.05"))
LIMIT = (
    int(os.getenv("IMMICH_STACK__LIMIT")) if os.getenv("IMMICH_STACK__LIMIT") else None
)

headers = {
    "x-api-key": API_KEY,
    "Accept": "application/json",
    "Content-Type": "application/json",
}


def main():
    resp = requests.get(f"{IMMICH_URL}/duplicates", headers=headers)
    resp.raise_for_status()
    duplicate_groups = resp.json()

    print(
        f"Found {len(duplicate_groups)} duplicate groups (DRY_RUN={DRY_RUN}, LIMIT={LIMIT})."
    )
    processed = 0

    for group in duplicate_groups:
        if LIMIT is not None and processed >= LIMIT:
            print(f"Reached limit of {LIMIT} groups. Stopping.")
            break

        group_id = group["duplicateId"]
        assets = group.get("assets", [])
        all_ids = [a["id"] for a in assets]

        if len(all_ids) < 2:
            continue

        # Order Immich's suggested best asset(s) first so it becomes the stack cover
        keep_ids = group.get("suggestedKeepAssetIds", [])
        other_ids = [aid for aid in all_ids if aid not in keep_ids]
        ordered_ids = keep_ids + other_ids

        cover_name = next(
            (a["originalFileName"] for a in assets if a["id"] == ordered_ids[0]),
            ordered_ids[0],
        )

        if DRY_RUN:
            print(
                f"[DRY RUN] Group {group_id}: would stack {len(ordered_ids)} assets (cover: {cover_name})"
            )
        else:
            # 1. Create the stack
            stack_resp = requests.post(
                f"{IMMICH_URL}/stacks",
                headers=headers,
                json={"assetIds": ordered_ids},
            )
            stack_resp.raise_for_status()
            stack_id = stack_resp.json()["id"]

            # 2. Dismiss this duplicate group from the review queue
            del_resp = requests.delete(
                f"{IMMICH_URL}/duplicates/{group_id}",
                headers=headers,
            )
            del_resp.raise_for_status()

            print(
                f"Stacked & dismissed {len(ordered_ids)} assets -> Stack {stack_id} (cover: {cover_name})"
            )
            time.sleep(SLEEP_SECONDS)

        processed += 1


if __name__ == "__main__":
    main()
