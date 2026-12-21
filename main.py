"""Entry point for Student Tracker.

Usage:
    python main.py          # Launch Tkinter GUI (default)
    python main.py --gui    # Launch Tkinter GUI
    python main.py --cli    # Launch interactive terminal menu (CLI)
"""

from __future__ import annotations

import argparse
import sys

from src.cli import run_cli
from src.gui import run_gui


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Student Tracker – Quản lý học sinh & xếp loại"
    )
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        "--cli",
        action="store_true",
        help="Chạy chương trình ở chế độ dòng lệnh (Terminal menu)",
    )
    mode_group.add_argument(
        "--gui",
        action="store_true",
        help="Chạy chương trình ở chế độ giao diện đồ họa (Tkinter - mặc định)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    if args.cli:
        run_cli()
    else:
        run_gui()


if __name__ == "__main__":
    main(sys.argv[1:])

