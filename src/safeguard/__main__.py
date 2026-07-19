"""CLI: python -m safeguard [--generate]"""
import argparse
import sys
from safeguard import Env


def main():
    parser = argparse.ArgumentParser(prog="safeguard")
    parser.add_argument("--generate", action="store_true", help="print .env.example template")
    args = parser.parse_args()

    if args.generate:
        print("Usage: create a config.py and import safeguard from there.")
        print()
        print("# .env.example — safeguard template")
        print()
        print("# Required")
        print("DATABASE_URL=postgresql://user:pass@localhost:5432/db")
        print("SECRET_KEY=your-secret-here")
        print()
        print("# Optional (with defaults)")
        print("PORT=8080")
        print("DEBUG=false")
        print("ALLOWED_HOSTS=localhost,127.0.0.1")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
