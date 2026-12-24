#!/usr/bin/env python3
"""Verify HardwareQuality (standalone AGPL-3.0 edition): syntax, zero ads, license hygiene, and assets."""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True

AGPL3_SHA256 = "8486a10c4393cee1c25392769ddd3b2d6c242d6ec7928e1414efff7dfb2f07ef"
EXPECTED_REPO = "mihomoQ/HardwareQuality"
REQUIRED_ASSETS = [
    "ref/upgrade_bash.sh",
    "ref/curl-impersonate/curl-impersonate-aarch64",
    "ref/curl-impersonate/curl-impersonate-i386",
    "ref/curl-impersonate/curl-impersonate-riscv64",
    "ref/curl-impersonate/curl-impersonate-x86_64",
]


def find_bash() -> str:
    env_bash = os.environ.get("BASH_BIN")
    if env_bash and Path(env_bash).is_file():
        return env_bash
    for candidate in (
        shutil.which("bash"),
        r"D:\Software\Git\bin\bash.exe",
        r"C:\Program Files\Git\bin\bash.exe",
    ):
        if candidate and Path(candidate).is_file():
            if candidate.lower().endswith(r"\system32\bash.exe"):
                continue
            return candidate
    raise RuntimeError("Could not locate a working bash executable.")


def run_bash(bash_bin: str, args: list[str], stdin_data: bytes | None = None, timeout: int = 30) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        [bash_bin, *args],
        input=stdin_data,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        timeout=timeout,
    )


def verify(script_path: Path, bash_bin: str) -> None:
    repo_root = script_path.resolve().parent

    # 1. Exact AGPL-3.0 LICENSE check
    lic_path = repo_root / "LICENSE"
    if not lic_path.is_file():
        raise AssertionError("LICENSE file is missing!")
    lic_raw = lic_path.read_bytes()
    if b"\r" in lic_raw:
        raise AssertionError("LICENSE contains CR bytes; must be pure LF.")
    if hashlib.sha256(lic_raw).hexdigest() != AGPL3_SHA256:
        raise AssertionError("LICENSE does not match verbatim GNU AGPLv3 SHA-256!")

    # 2. Required runtime assets & forbidden ad files
    for rel in REQUIRED_ASSETS:
        if not (repo_root / rel).is_file():
            raise AssertionError(f"Missing required runtime asset: {rel}")
    for p in repo_root.rglob("*"):
        if ".git" in p.parts:
            continue
        if re.search(r"(?:^|/)(?:ad\d*|sponsor)\.ans$", p.relative_to(repo_root).as_posix()):
            raise AssertionError(f"Ad/sponsor .ans file still present: {p}")

    # 3. Pure LF & static hygiene on hardware.sh
    raw = script_path.read_bytes()
    if b"\r" in raw:
        raise AssertionError(f"{script_path} contains CR (\\r) characters; must be pure LF.")
    text = raw.decode("utf-8")

    if f"https://github.com/{EXPECTED_REPO}" not in text:
        raise AssertionError(f"Missing repo URL https://github.com/{EXPECTED_REPO}")
    if f"https://github.com/{EXPECTED_REPO}/raw/" not in text:
        raise AssertionError("rawgithub does not point to standalone repo")
    if f"https://testingcf.jsdelivr.net/gh/{EXPECTED_REPO}@" not in text:
        raise AssertionError("jsDelivr fallback does not point to standalone repo")
    if "GNU Affero General Public License v3.0 (AGPL-3.0)" not in text:
        raise AssertionError("Missing AGPL-3.0 modification header")

    for forbidden in (
        "XYCS-1.0",
        "show_ad",
        "ADLines",
        "sponsor.ans",
        "ad$i.ans",
        "Hardware.Check.Place",
        "https://Check.Place",
        "myip.check.place",
        "http://upload.check.place",
    ):
        if forbidden in text:
            raise AssertionError(f"Forbidden token found in {script_path}: {forbidden}")

    for lineno, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("#"):
            continue
        if "xykt/HardwareQuality" in line:
            raise AssertionError(f"Active xykt/HardwareQuality URL on line {lineno}: {line}")

    # 4. bash -n syntax check
    syn = run_bash(bash_bin, ["-n", str(script_path)])
    if syn.returncode != 0:
        raise AssertionError(f"bash -n failed:\n{syn.stderr.decode('utf-8', 'replace')}")

    # 5. Instant -h check (zero network)
    hlp = run_bash(bash_bin, [str(script_path), "-h"], timeout=10)
    hlp_out = hlp.stdout.decode("utf-8", "replace")
    if hlp.returncode != 0 or "HARDWARE QUALITY CHECK SCRIPT 硬件质量体检脚本" not in hlp_out:
        raise AssertionError(f"-h check failed (rc={hlp.returncode}): {hlp_out!r}")
    if "Check.Place" in hlp_out:
        raise AssertionError(f"-h output still mentions Check.Place: {hlp_out!r}")

    # 6. Verify -M menu is disabled instantly at CLI entrypoint (zero network, exits 1)
    m_cli = run_bash(bash_bin, [str(script_path), "-M"], timeout=10)
    if m_cli.returncode != 1 or "AGPL-3.0" not in m_cli.stdout.decode("utf-8", "replace"):
        raise AssertionError(f"CLI -M guard check failed: rc={m_cli.returncode}, out={m_cli.stdout!r}")
    prefix = text.split("\nadaptoslocale\n", 1)[0]

    # 7. Verify show_head omits blank shead[bash] line cleanly
    head_test = run_bash(
        bash_bin,
        ["-s"],
        stdin_data=(prefix + '\nIP="1.2.3.4"; IPhide="1.2.*.*"; YY="cn"; set_language; show_head\n').encode("utf-8"),
        timeout=10,
    )
    head_out = head_test.stdout.decode("utf-8", "replace")
    if head_test.returncode != 0 or f"https://github.com/{EXPECTED_REPO}" not in head_out or "Check.Place" in head_out:
        raise AssertionError(f"show_head check failed: rc={head_test.returncode}, out={head_out!r}")

    print("[PASS] HardwareQuality verification passed (AGPL-3.0, zero ads/xykt/Check.Place, bash -n, -h, -M, show_head)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify HardwareQuality standalone AGPL-3.0 repo.")
    parser.add_argument("script", type=Path, default=Path("hardware.sh"), nargs="?")
    args = parser.parse_args()
    verify(args.script, find_bash())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
