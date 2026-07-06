#!/usr/bin/env python3
"""Roohu AI - Main entry point v2.0"""

import argparse

from agents.manager import run


def run_cli():
    """Run CLI interface."""
    print("=" * 40)
    print("Welcome to Roohu AI v2.0")
    print("=" * 40)

    while True:
        user = input("\nYou: ")

        if user.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        reply = run(user)

        try:
            print("\nRoohu:", reply)
        except UnicodeEncodeError:
            print("\nRoohu:", reply.encode('utf-8', errors='replace').decode('utf-8'))


def run_gui():
    """Run GUI interface."""
    from ui.main_window import run_gui as gui_main
    gui_main()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Roohu AI - Autonomous AI Assistant")
    parser.add_argument("--gui", action="store_true", help="Run with GUI interface")
    parser.add_argument("--cli", action="store_true", help="Run with CLI interface (default)")
    args = parser.parse_args()

    if args.gui:
        run_gui()
    else:
        run_cli()


if __name__ == "__main__":
    main()
