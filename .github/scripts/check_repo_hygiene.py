"""Check repository layout, forbidden files, size limits, and local path leaks."""

import os
import re
import subprocess
import sys

ROOT_WHITELIST = {
    "README.md",
    "AGENTS.md",
    "CLAUDE.md",
    "CONTRIBUTING.md",
    "HANDOFF.md",
    ".gitignore",
    ".gitattributes",
    ".github",
    "10_Reference",
    "20_Engineering",
    "30_Deliverables",
    "90_Archive",
}
FORBIDDEN_NAMES = {"desktop.ini", "thumbs.db", ".ds_store"}
FORBIDDEN_EXTS = {".gdoc", ".gsheet", ".gslides", ".tmp", ".log"}
AI_SCRATCH_FILES = {"task_plan.md", "progress.md", "findings.md"}
LEGACY_ALLOWED_SCRATCH = {
    "20_Engineering/02_Specs_and_Electronics/EBB36_V1.2.1_DFU刷写留证_20261204/kimi_session_notes/task_plan.md"
}
MAX_BYTES = 50 * 1024 * 1024
TEXT_EXTS = {".md", ".cfg", ".py", ".ps1", ".sh", ".json", ".csv", ".txt", ".html", ".yml", ".yaml"}
WIN_PATH_RE = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+[^\\/%<$\s]+")
UNIX_PATH_RE = re.compile(r"/home/(?!biqu\b)\w+")


def git_tracked_files() -> list[str]:
    out = subprocess.check_output(["git", "-c", "core.quotepath=false", "ls-files", "-z"])
    return [p.decode("utf-8", errors="replace") for p in out.split(b"\0") if p]


def main() -> int:
    errors = 0
    warnings = 0
    files = git_tracked_files()
    top_entries = {p.split("/", 1)[0] for p in files}

    for entry in sorted(top_entries - ROOT_WHITELIST):
        print(f"::error file={entry}::Top-level entry '{entry}' is outside root whitelist.")
        errors += 1

    for path in files:
        name = os.path.basename(path)
        lower_name = name.lower()
        _, ext = os.path.splitext(lower_name)

        if lower_name in FORBIDDEN_NAMES:
            print(f"::error file={path}::Forbidden OS/Drive metadata file '{name}'.")
            errors += 1
        if ext in FORBIDDEN_EXTS:
            print(f"::error file={path}::Forbidden file extension '{ext}'.")
            errors += 1
        if not path.startswith("90_Archive/") and path not in LEGACY_ALLOWED_SCRATCH and lower_name in AI_SCRATCH_FILES:
            print(f"::error file={path}::AI scratch file '{name}' is not allowed outside 90_Archive/.")
            errors += 1

        if os.path.isfile(path):
            size = os.path.getsize(path)
            if size >= MAX_BYTES:
                mb = size / (1024 * 1024)
                print(f"::error file={path}::File size {mb:.1f} MiB exceeds 50 MiB limit.")
                errors += 1

            is_active_text = (
                path.startswith(("20_Engineering/", "30_Deliverables/")) or "/" not in path
            ) and ext in TEXT_EXTS
            if is_active_text:
                try:
                    with open(path, "r", encoding="utf-8", errors="ignore") as f:
                        for lineno, line in enumerate(f, 1):
                            if WIN_PATH_RE.search(line) or UNIX_PATH_RE.search(line):
                                print(
                                    f"::warning file={path},line={lineno}::Possible local user path detected; sanitize to %USERPROFILE% or %LOCALAPPDATA%."
                                )
                                warnings += 1
                except OSError as exc:
                    print(f"::warning file={path}::Could not read file for privacy scan: {exc}")

    print(f"Hygiene check finished: {len(files)} tracked files, {errors} error(s), {warnings} warning(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
