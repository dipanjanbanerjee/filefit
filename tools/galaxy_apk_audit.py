"""Record metadata and license texts; never output APK, bytecode or signing keys."""
from __future__ import annotations
import argparse
import email
import hashlib
import io
import json
import os
from pathlib import Path
import re
import struct
import zipfile

def sha(data):
    return hashlib.sha256(data).hexdigest()

def elf_load_alignments(data):
    if data[:4] != b"\x7fELF":
        return []
    if data[4:6] != b"\x02\x01":
        raise ValueError("Expected a 64-bit little-endian ELF")
    phoff = struct.unpack_from("<Q", data, 32)[0]
    entsize, count = struct.unpack_from("<HH", data, 54)
    align = []
    for i in range(count):
        offset = phoff + i * entsize
        if struct.unpack_from("<I", data, offset)[0] == 1:
            align.append(struct.unpack_from("<Q", data, offset + 48)[0])
    return align

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("apk", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--inspect-only", action="store_true", help="Allow old APK inspection")
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    notices = args.output / "package-notices"
    notices.mkdir(exist_ok=True)
    report = {"commit": os.environ.get("GITHUB_SHA"), "build_number": os.environ.get("GITHUB_RUN_NUMBER"),
              "apk_sha256": sha(args.apk.read_bytes()), "packages": [], "native_libraries": [], "problems": []}
    with zipfile.ZipFile(args.apk) as apk:
        with zipfile.ZipFile(io.BytesIO(apk.read("assets/app.zip"))) as app:
            names = app.namelist()
            report["app_paths"] = sorted(names)
            required = ["assets/licenses/FileFit-MIT.txt", "assets/licenses/AGPL-3.0.txt", "assets/licenses/NOTICE.txt"]
            for n in required:
                if n not in names:
                    report["problems"].append("Missing " + n)
            for n in names:
                if "updater." in n.lower() or "upi_qr" in n.lower():
                    report["problems"].append("Unexpected updater / donation asset: " + n)
            main_files = [n for n in names if n in ("main.py", "main.pyc")]
            if not main_files:
                report["problems"].append("Main module absent")
            for n in main_files:
                b = app.read(n)
                for token in (b"upi://pay", b"Download update", b"Check for updates", b"FILEFIT_DEMO_SUPPORT"):
                    if token in b:
                        report["problems"].append("Unexpected app marker: " + token.decode())
            if not any(n in ("galaxy_build_info.py", "galaxy_build_info.pyc") for n in names):
                report["problems"].append("Build-specific source link absent")
        with zipfile.ZipFile(io.BytesIO(apk.read("assets/sitepackages.zip"))) as packages:
            for n in sorted(packages.namelist()):
                if n.endswith(".dist-info/METADATA"):
                    msg = email.message_from_bytes(packages.read(n))
                    wheel_name = n.rsplit("/", 1)[0] + "/WHEEL"
                    wheel = email.message_from_bytes(packages.read(wheel_name)) if wheel_name in packages.namelist() else email.message.Message()
                    report["packages"].append({k: msg.get(k) for k in ("Name", "Version", "License-Expression", "License", "Home-page")} |
                                              {"Project-URL": msg.get_all("Project-URL", []),
                                               "wheel_generator": wheel.get("Generator"),
                                               "wheel_tags": wheel.get_all("Tag", [])})
                if ".dist-info/" in n and not n.endswith("/"):
                    name = n.split(".dist-info/", 1)[1].lower()
                    if any(x in name for x in ("license", "copying", "notice", "copyright")):
                        safe = re.sub(r"[^A-Za-z0-9_.-]", "_", n)
                        (notices / safe).write_bytes(packages.read(n))
        for n in sorted(apk.namelist()):
            if n.startswith("lib/") and n.endswith(".so"):
                b = apk.read(n)
                a = elf_load_alignments(b)
                report["native_libraries"].append({"path": n, "sha256": sha(b), "load_alignments": a})
                if not a or min(a) < 16384:
                    report["problems"].append("Native ELF alignment needs review: " + n)
        if "assets/flutter_assets/NOTICES.Z" in apk.namelist():
            (notices / "flutter-NOTICES.Z").write_bytes(apk.read("assets/flutter_assets/NOTICES.Z"))
    (args.output / "apk-audit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"Recorded {len(report['packages'])} packages and {len(report['native_libraries'])} native libraries")
    for problem in report["problems"]:
        print(problem)
    if report["problems"] and not args.inspect_only:
        raise SystemExit("APK audit failed; do not distribute")

if __name__ == "__main__":
    main()
