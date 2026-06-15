"""Compatibility CLI entry point.

Run with:
    python multiRecon.py --target example.com --mode passive
"""

from multiRecon.main import sync_main


if __name__ == "__main__":
    raise SystemExit(sync_main())
