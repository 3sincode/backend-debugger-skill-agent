#!/usr/bin/env python3
"""Safe, dependency-free backend environment reconnaissance.

This script intentionally avoids printing environment values or secrets.
It reports tool availability, repository markers, env-key hygiene, likely
runtime commands, Git state, and common local port reachability.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable

SECRET_KEY_PATTERN = re.compile(
    r"(SECRET|TOKEN|PASSWORD|PASS|PRIVATE|API[_-]?KEY|COOKIE|SESSION|AUTH|CREDENTIAL|DSN|DATABASE_URL)",
    re.IGNORECASE,
)

TOOLS: dict[str, list[str]] = {
    "git": ["git", "--version"],
    "node": ["node", "--version"],
    "npm": ["npm", "--version"],
    "pnpm": ["pnpm", "--version"],
    "yarn": ["yarn", "--version"],
    "bun": ["bun", "--version"],
    "python": [sys.executable, "--version"],
    "go": ["go", "version"],
    "php": ["php", "--version"],
    "composer": ["composer", "--version"],
    "java": ["java", "-version"],
    "dotnet": ["dotnet", "--version"],
    "ruby": ["ruby", "--version"],
    "docker": ["docker", "--version"],
}

MARKERS: dict[str, str] = {
    "package.json": "Node.js package",
    "package-lock.json": "npm lockfile",
    "pnpm-lock.yaml": "pnpm lockfile",
    "yarn.lock": "Yarn lockfile",
    "bun.lock": "Bun lockfile",
    "bun.lockb": "Bun lockfile",
    "tsconfig.json": "TypeScript configuration",
    "pyproject.toml": "Python project",
    "requirements.txt": "Python requirements",
    "Pipfile": "Python Pipenv project",
    "poetry.lock": "Poetry lockfile",
    "go.mod": "Go module",
    "go.work": "Go workspace",
    "composer.json": "PHP Composer project",
    "composer.lock": "Composer lockfile",
    "pom.xml": "Maven project",
    "build.gradle": "Gradle project",
    "build.gradle.kts": "Gradle Kotlin project",
    "Gemfile": "Ruby bundle",
    "Cargo.toml": "Rust project",
    "Dockerfile": "Docker image definition",
    "docker-compose.yml": "Docker Compose",
    "docker-compose.yaml": "Docker Compose",
    "compose.yml": "Docker Compose",
    "compose.yaml": "Docker Compose",
    "AGENTS.md": "Agent instructions",
    "README.md": "Project documentation",
}

COMMON_PORTS: dict[int, str] = {
    80: "HTTP",
    443: "HTTPS",
    3000: "Common Node/frontend/backend",
    3306: "MySQL/MariaDB",
    4000: "Common API",
    5000: "Common Flask/API",
    5432: "PostgreSQL",
    6379: "Redis",
    8000: "Common Django/FastAPI/API",
    8080: "Common API/proxy",
    1337: "Strapi",
    27017: "MongoDB",
}

ENV_FILES = [".env", ".env.local", ".env.development", ".env.test", ".env.production"]
ENV_EXAMPLES = [".env.example", ".env.sample", ".env.template"]


@dataclass
class CommandResult:
    available: bool
    version: str | None = None
    error: str | None = None


def run_command(command: list[str], cwd: Path, timeout: float = 5.0) -> CommandResult:
    executable = command[0]
    if executable != sys.executable and shutil.which(executable) is None:
        return CommandResult(available=False)
    try:
        completed = subprocess.run(
            command,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=timeout,
            check=False,
        )
        output = " ".join(completed.stdout.strip().splitlines()[:2]).strip()
        return CommandResult(
            available=True,
            version=output or f"exit code {completed.returncode}",
            error=None if completed.returncode == 0 else f"exit code {completed.returncode}",
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return CommandResult(available=True, error=type(exc).__name__)


def parse_env_keys(path: Path) -> dict[str, Any]:
    result: dict[str, Any] = {
        "file": str(path.name),
        "exists": path.exists(),
        "keys": [],
        "duplicate_keys": [],
        "suspicious_lines": [],
        "contains_crlf": False,
        "ends_with_newline": None,
    }
    if not path.exists() or not path.is_file():
        return result

    raw = path.read_bytes()
    result["contains_crlf"] = b"\r\n" in raw
    result["ends_with_newline"] = raw.endswith((b"\n", b"\r")) if raw else True
    text = raw.decode("utf-8-sig", errors="replace")
    seen: set[str] = set()
    duplicates: set[str] = set()
    keys: list[str] = []

    for line_number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        candidate = stripped[7:].lstrip() if stripped.startswith("export ") else stripped
        if "=" not in candidate:
            result["suspicious_lines"].append({"line": line_number, "issue": "missing '='"})
            continue
        raw_key, _value = candidate.split("=", 1)
        key = raw_key.strip()
        if not key:
            result["suspicious_lines"].append({"line": line_number, "issue": "empty key"})
            continue
        if raw_key != raw_key.strip():
            result["suspicious_lines"].append({"line": line_number, "issue": "whitespace around key"})
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]*", key):
            result["suspicious_lines"].append({"line": line_number, "issue": "unusual key characters"})
        if key in seen:
            duplicates.add(key)
        seen.add(key)
        keys.append(key)

    result["keys"] = sorted(set(keys))
    result["duplicate_keys"] = sorted(duplicates)
    return result


def compare_env(example: dict[str, Any], actual: dict[str, Any]) -> dict[str, Any]:
    example_keys = set(example.get("keys", []))
    actual_keys = set(actual.get("keys", []))
    missing = sorted(example_keys - actual_keys)
    extra = sorted(actual_keys - example_keys)
    return {
        "example": example.get("file"),
        "actual": actual.get("file"),
        "missing_keys": missing,
        "extra_keys": extra,
    }


def redact_key_list(keys: Iterable[str]) -> list[str]:
    # Key names are normally safe and useful; mark sensitive-looking names so
    # callers remember not to print their values elsewhere.
    return [f"{key} [sensitive-name]" if SECRET_KEY_PATTERN.search(key) else key for key in keys]


def check_port(port: int, timeout: float = 0.15) -> bool:
    for host in ("127.0.0.1", "::1"):
        family = socket.AF_INET6 if ":" in host else socket.AF_INET
        sock = socket.socket(family, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        try:
            if sock.connect_ex((host, port)) == 0:
                return True
        except OSError:
            pass
        finally:
            sock.close()
    return False


def git_info(cwd: Path) -> dict[str, Any]:
    if shutil.which("git") is None:
        return {"available": False}
    inside = run_command(["git", "rev-parse", "--is-inside-work-tree"], cwd)
    if not inside.available or not inside.version or "true" not in inside.version.lower():
        return {"available": True, "inside_work_tree": False}

    def output(args: list[str]) -> str | None:
        result = run_command(["git", *args], cwd)
        return result.version if result.available else None

    status = output(["status", "--short"])
    lines = [] if not status else status.splitlines()
    return {
        "available": True,
        "inside_work_tree": True,
        "root": output(["rev-parse", "--show-toplevel"]),
        "branch": output(["branch", "--show-current"]),
        "commit": output(["rev-parse", "--short", "HEAD"]),
        "changed_entries_count": len(lines),
        "status_preview": lines[:20],
    }


def package_scripts(cwd: Path) -> dict[str, Any]:
    package_json = cwd / "package.json"
    if not package_json.exists():
        return {}
    try:
        data = json.loads(package_json.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"error": type(exc).__name__}
    scripts = data.get("scripts") or {}
    return {
        "name": data.get("name"),
        "package_manager": data.get("packageManager"),
        "scripts": sorted(scripts.keys()),
        "type": data.get("type"),
        "engines": data.get("engines"),
    }


def collect(cwd: Path, include_ports: bool) -> dict[str, Any]:
    tools = {name: asdict(run_command(command, cwd)) for name, command in TOOLS.items()}
    markers = [
        {"path": name, "meaning": meaning}
        for name, meaning in MARKERS.items()
        if (cwd / name).exists()
    ]

    env_reports = [parse_env_keys(cwd / name) for name in [*ENV_FILES, *ENV_EXAMPLES]]
    existing_env = [report for report in env_reports if report["exists"]]
    for report in existing_env:
        report["keys"] = redact_key_list(report["keys"])
        report["duplicate_keys"] = redact_key_list(report["duplicate_keys"])

    comparison = None
    example_path = next((cwd / name for name in ENV_EXAMPLES if (cwd / name).exists()), None)
    actual_path = next((cwd / name for name in ENV_FILES if (cwd / name).exists()), None)
    if example_path and actual_path:
        # Reparse without display annotations for exact comparison.
        comparison = compare_env(parse_env_keys(example_path), parse_env_keys(actual_path))
        comparison["missing_keys"] = redact_key_list(comparison["missing_keys"])
        comparison["extra_keys"] = redact_key_list(comparison["extra_keys"])

    ports = []
    if include_ports:
        ports = [
            {"port": port, "label": label, "listening_locally": check_port(port)}
            for port, label in COMMON_PORTS.items()
        ]

    warnings: list[str] = []
    lockfiles = [name for name in ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb") if (cwd / name).exists()]
    if len(lockfiles) > 1:
        warnings.append(f"Multiple JavaScript lockfiles found: {', '.join(lockfiles)}")
    for report in existing_env:
        if report["duplicate_keys"]:
            warnings.append(f"Duplicate keys in {report['file']}: {', '.join(report['duplicate_keys'])}")
        if report["suspicious_lines"]:
            warnings.append(f"Suspicious env syntax in {report['file']} on {len(report['suspicious_lines'])} line(s)")
    if comparison and comparison["missing_keys"]:
        warnings.append(f"Keys present in {comparison['example']} but absent from {comparison['actual']}: {', '.join(comparison['missing_keys'])}")

    return {
        "notice": "No environment values or secret contents were printed.",
        "cwd": str(cwd),
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "python_executable": sys.executable,
            "python_version": platform.python_version(),
        },
        "git": git_info(cwd),
        "markers": markers,
        "package_json": package_scripts(cwd),
        "tools": tools,
        "env_files": existing_env,
        "env_example_comparison": comparison,
        "ports": ports,
        "warnings": warnings,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines: list[str] = ["# Backend Diagnostic Snapshot", "", f"- CWD: `{report['cwd']}`", f"- Platform: {report['platform']['system']} {report['platform']['release']} ({report['platform']['machine']})", f"- Safety: {report['notice']}", ""]

    if report["warnings"]:
        lines.extend(["## Warnings", ""])
        lines.extend(f"- {warning}" for warning in report["warnings"])
        lines.append("")

    lines.extend(["## Project markers", ""])
    if report["markers"]:
        lines.extend(f"- `{item['path']}` — {item['meaning']}" for item in report["markers"])
    else:
        lines.append("- No common root-level project markers found.")
    lines.append("")

    lines.extend(["## Tools", ""])
    for name, info in report["tools"].items():
        if not info["available"]:
            lines.append(f"- {name}: not found")
        else:
            version = info.get("version") or info.get("error") or "available"
            lines.append(f"- {name}: `{version}`")
    lines.append("")

    git = report["git"]
    lines.extend(["## Git", ""])
    if not git.get("available"):
        lines.append("- Git not found.")
    elif not git.get("inside_work_tree"):
        lines.append("- Current directory is not inside a Git work tree.")
    else:
        lines.append(f"- Root: `{git.get('root')}`")
        lines.append(f"- Branch: `{git.get('branch')}`")
        lines.append(f"- Commit: `{git.get('commit')}`")
        lines.append(f"- Changed entries: {git.get('changed_entries_count')}")
    lines.append("")

    if report["env_files"]:
        lines.extend(["## Environment-file hygiene", ""])
        for env in report["env_files"]:
            lines.append(f"### `{env['file']}`")
            lines.append(f"- Keys: {', '.join(env['keys']) if env['keys'] else '(none detected)'}")
            lines.append(f"- Duplicate keys: {', '.join(env['duplicate_keys']) if env['duplicate_keys'] else 'none'}")
            lines.append(f"- Suspicious syntax lines: {len(env['suspicious_lines'])}")
            lines.append(f"- CRLF detected: {env['contains_crlf']}")
            lines.append(f"- Ends with newline: {env['ends_with_newline']}")
            lines.append("")

    if report["ports"]:
        lines.extend(["## Common local ports", ""])
        for item in report["ports"]:
            state = "listening" if item["listening_locally"] else "closed/unreachable"
            lines.append(f"- {item['port']} ({item['label']}): {state}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default=".", help="Repository/project root to inspect")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of Markdown")
    parser.add_argument("--no-ports", action="store_true", help="Skip common localhost port checks")
    args = parser.parse_args()

    cwd = Path(args.path).expanduser().resolve()
    if not cwd.exists() or not cwd.is_dir():
        print(f"error: not a directory: {cwd}", file=sys.stderr)
        return 2

    report = collect(cwd, include_ports=not args.no_ports)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(render_markdown(report), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
