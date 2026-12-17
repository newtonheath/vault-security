#!/usr/bin/env python3
"""Report token presence without fetching secrets or making network requests."""

import os
import sys


def main():
    # Environment values cannot reveal whether a vault or a raw export supplied them.
    print("Source: environment (origin unknown)")
    for name in ("DEMO_TOKEN", "DEMO_EXTRA_TOKEN"):
        presence = "present" if os.environ.get(name) else "missing"
        print(f"{name}: {presence}")
    return 0 if os.environ.get("DEMO_TOKEN") else 1


if __name__ == "__main__":
    sys.exit(main())
