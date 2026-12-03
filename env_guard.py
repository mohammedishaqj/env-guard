#!/usr/bin/env python3
"""env-guard: Zero-dependency .env validator and secret scanner for local dev & CI."""

import argparse
import os
import re
import sys
from pathlib import Path

SECRET_PATTERNS = [
    ("GitHub Token", re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}")),
    ("GitHub Fine-Grained PAT", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("AWS Access Key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("Private Key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("OpenAI/Stripe-style Key", re.compile(r"sk-[A-Za-z0-9]{20,}")),
]

IGNORE_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}


def parse_env(path: Path) -> dict[str, str]:
    data: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, val = stripped.split("=", 1)
        data[key.strip()] = val.strip().strip('"').strip("'")
    return data


def cmd_check(env_path: Path, example_path: Path) -> int:
    if not env_path.exists():
        print(f"Error: {env_path} not found.", file=sys.stderr)
        return 1
    if not example_path.exists():
        print(f"Error: {example_path} not found.", file=sys.stderr)
        return 1

    env_vars = parse_env(env_path)
    example_vars = parse_env(example_path)

    missing = [k for k in example_vars if k not in env_vars]
    empty = [k for k in example_vars if k in env_vars and env_vars[k] == ""]
    extra = [k for k in env_vars if k not in example_vars]

    if missing:
        print(f"MISSING in {env_path}: {', '.join(missing)}")
    if empty:
        print(f"EMPTY in {env_path}: {', '.join(empty)}")
    if extra:
        print(f"EXTRA (not in {example_path}): {', '.join(extra)}")

    if not missing and not empty:
        print(f"OK: {env_path} matches {example_path} ({len(example_vars)} keys).")
        return 0
    return 1


def cmd_init(env_path: Path, example_path: Path) -> int:
    if not env_path.exists():
        print(f"Error: {env_path} not found.", file=sys.stderr)
        return 1

    lines_out: list[str] = []
    for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            lines_out.append(line)
        else:
            key, _ = stripped.split("=", 1)
            lines_out.append(f"{key.strip()}=")

    example_path.write_text("\n".join(lines_out) + "\n", encoding="utf-8")
    print(f"Generated {example_path} from {env_path}.")
    return 0


def cmd_scan(root: Path) -> int:
    findings: list[tuple[Path, int, str]] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for fname in filenames:
            if fname.startswith(".env") and fname != ".env.example":
                continue
            fpath = Path(dirpath) / fname
            try:
                text = fpath.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for lineno, line in enumerate(text.splitlines(), start=1):
                for label, pattern in SECRET_PATTERNS:
                    if pattern.search(line):
                        findings.append((fpath, lineno, label))

    if findings:
        print("Potential secrets detected:")
        for fpath, lineno, label in findings:
            print(f"  {fpath}:{lineno} [{label}]")
        return 1

    print("OK: No hardcoded secrets found.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="env-guard",
        description="Zero-dependency .env validator and secret scanner.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Validate .env against .env.example")
    p_check.add_argument("--env", default=".env", type=Path)
    p_check.add_argument("--example", default=".env.example", type=Path)

    p_init = sub.add_parser("init", help="Generate .env.example from .env")
    p_init.add_argument("--env", default=".env", type=Path)
    p_init.add_argument("--example", default=".env.example", type=Path)

    p_scan = sub.add_parser("scan", help="Scan directory for hardcoded secrets")
    p_scan.add_argument("path", nargs="?", default=".", type=Path)

    args = parser.parse_args()
    if args.command == "check":
        return cmd_check(args.env, args.example)
    if args.command == "init":
        return cmd_init(args.env, args.example)
    if args.command == "scan":
        return cmd_scan(args.path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
