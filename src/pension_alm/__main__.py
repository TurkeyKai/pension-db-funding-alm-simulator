"""Allow running as `python3 -m pension_alm`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
