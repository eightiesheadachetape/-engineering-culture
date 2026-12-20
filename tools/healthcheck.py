#!/usr/bin/env python3
import sys
import urllib.error
import urllib.request


def main() -> int:
    if len(sys.argv) != 2:
        return 2
    base_url = sys.argv[1].rstrip("/")
    req = urllib.request.Request(f"{base_url}/health", method="GET")
    try:
        with urllib.request.urlopen(req, timeout=5.0) as resp:
            return 0 if resp.status == 200 else 1
    except (urllib.error.URLError, TimeoutError, ValueError):
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
