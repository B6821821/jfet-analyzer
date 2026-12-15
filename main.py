"""Convenience entry point.

Run:
  python main.py demo
  python main.py transfer --idss 8 --vp -4
  python main.py self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
"""

from src.main import main

if __name__ == "__main__":
    raise SystemExit(main())
