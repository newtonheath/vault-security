#!/usr/bin/env python3
"""Retrieve a demo token without printing it or making network requests."""

import sys

from token_reader import get_token


def main():
    # The helper warns on environment fallback and stops on vault retrieval failures.
    try:
        token = get_token("DEMO_TOKEN")
    except RuntimeError as error:
        print(str(error), file=sys.stderr)
        return 1
    if token:
        print("DEMO_TOKEN: present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
