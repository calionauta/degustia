#!/usr/bin/env python3
"""Two gates that catch the two ways client data entered this repo before.

Both bugs are real, from the repo's own history:

1. **A report was committed.** `.gitignore` listed `degustia-output/`, but seven
   files were already tracked, so the rule never applied. Ignoring a path does
   not untrack it.

2. **The ignore rule and the index disagreed.** Someone added the rule and
   trusted it. Nothing checked.

Run: python3 tests/test_no_client_data.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Shapes of a client-facing report. A test fixture may legitimately carry these
# keys (it exercises the renderer), so fixtures are exempt by path.
REPORT_KEYS = {"dores_mapeadas", "oportunidades", "titulo_curto"}
FIXTURE_MARKERS = ("tests/golden/", "tests/fixtures/", "assets/")

PII = re.compile(
    r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}"          # email
    r"|\+55\s?\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4}"        # BR mobile
    r"|\b\d{3}\.\d{3}\.\d{3}-\d{2}\b",                 # CPF
    re.I,
)
# Not personal data: placeholders, our own infrastructure, and vendor contacts
# that are published *in the vendor's own licence* (the catalogue must be able
# to say where a licensing exception is requested).
PII_ALLOW = (
    "exemplo.com",
    "example.com",
    "@github.com",
    "server.calionauta.com",
    "root@",
    "superdesign.dev",
)

failures: list[str] = []


def tracked_files() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout
    return [f for f in out.splitlines() if f]


def check_report_not_committed(files: list[str]) -> None:
    for rel in files:
        if any(m in rel for m in FIXTURE_MARKERS):
            continue
        if not rel.endswith(".json"):
            continue
        try:
            data = json.loads((ROOT / rel).read_text())
        except Exception:
            continue
        if isinstance(data, dict) and REPORT_KEYS & set(data):
            failures.append(
                f"client report committed: {rel}\n"
                f"    a report names a real business — generate it locally, "
                f"outside the repo"
            )


def check_ignored_is_not_tracked(files: list[str]) -> None:
    """The actual bug: the repo's own .gitignore lists a path git still tracks.

    `git check-ignore` reports nothing for an already-tracked file, so the naive
    check silently passes — that is exactly how seven report files survived an
    ignore rule. `--no-index` gives the verdict the rule *would* have had; we
    then keep only rules from THIS repo's .gitignore, because a machine's global
    gitignore is not the repository's contract.
    """
    if not files:
        return
    proc = subprocess.run(
        ["git", "check-ignore", "--no-index", "-v", "--stdin"],
        cwd=ROOT,
        input="\n".join(files),
        capture_output=True,
        text=True,
    )
    for line in proc.stdout.splitlines():
        if not line.strip():
            continue
        source, _, rest = line.partition("\t")
        path = rest.strip()
        # source is relative: ".gitignore:<line>:<pattern>", or an absolute
        # path for a rule inherited from outside the repo.
        if source.startswith("."):
            if not source.startswith(".gitignore:"):
                continue  # e.g. ".git/info/exclude" — not the repo contract
        elif not source.startswith(f"{ROOT}/.gitignore:"):
            continue  # a global gitignore is the machine's, not the repo's
        failures.append(
            f"tracked but ignored: {path}\n"
            f"    the repo's .gitignore lists it and git tracks it anyway — "
            f"`git rm --cached` is what removes it, not the rule ({source})"
        )


def check_pii(files: list[str]) -> None:
    for rel in files:
        if Path(rel).suffix not in {".json", ".md", ".txt", ".py", ".html", ".yaml", ".yml"}:
            continue
        try:
            text = (ROOT / rel).read_text(errors="ignore")
        except Exception:
            continue
        for hit in PII.findall(text):
            if any(a in hit for a in PII_ALLOW):
                continue
            failures.append(f"possible personal data in {rel}: {hit}")


def main() -> int:
    files = tracked_files()
    if not files:
        print("test_no_client_data: nothing tracked yet (run after `git add`)")
        return 0
    check_report_not_committed(files)
    check_ignored_is_not_tracked(files)
    check_pii(files)
    if failures:
        print("test_no_client_data: FAILED", file=sys.stderr)
        for f in failures:
            print(f"  ✗ {f}", file=sys.stderr)
        return 1
    print(f"test_no_client_data: ok ({len(files)} tracked files, no client data)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
