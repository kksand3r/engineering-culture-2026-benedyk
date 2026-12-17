#!/usr/bin/env python3
"""Перевірка доступності HTTP-ендпойнта /health."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request


def main() -> int:
    raw_url = (
        sys.argv[1]
        if len(sys.argv) > 1
        else os.getenv("HEALTHCHECK_URL", "http://127.0.0.1:8000/health")
    )
    url = raw_url if raw_url.rstrip("/").endswith("/health") else f"{raw_url.rstrip('/')}/health"
    try:
        with urllib.request.urlopen(url, timeout=3.0) as response:
            if response.status != 200:
                print(f"UNHEALTHY: HTTP {response.status}", file=sys.stderr)
                return 1
            data = json.loads(response.read().decode("utf-8"))
            if data.get("status") != "ok":
                print(f"UNHEALTHY: unexpected body {data}", file=sys.stderr)
                return 1
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"UNHEALTHY: {exc}", file=sys.stderr)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
