"""Build and verify the local preview package. Publishing and tagging are separate."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

RELEASE_CERT = "0e3240bf88b9863adc191700be7418d3f769ae64d709fb2f046359c8b46dbc15"


def apk_version(badging, expected):
    match = re.search(r"^package: name='com\.nagraksha\.firstaid' versionCode='(\d+)' "
                      r"versionName='([A-Za-z0-9][A-Za-z0-9.+_-]*)'", badging, re.MULTILINE)
    if not match or (expected and expected != match[2]):
        raise ValueError("Unexpected APK package or version")
    return match[2], int(match[1])


def verify_signer(report, expected):
    digests = re.findall(r"^Signer #\d+ certificate SHA-256 digest: ([0-9a-f]{64})$", report,
                         re.MULTILINE | re.IGNORECASE)
    if len(digests) != 1 or digests[0].lower() != expected.lower():
        raise ValueError("Unexpected APK signing certificate")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-dir", type=Path, default=Path("."))
    parser.add_argument("--version", help="Require this exact embedded version name")
    parser.add_argument("--output-dir", type=Path, default=Path("release"))
    args = parser.parse_args()
    root = args.project_dir.resolve()
    output = args.output_dir.resolve()
    sdk = os.getenv("ANDROID_HOME") or os.getenv("ANDROID_SDK_ROOT")
    store = os.getenv("NAGRAKSHA_KEYSTORE")
    if not sdk or not store or not Path(store).is_file() or not os.getenv("NAGRAKSHA_STORE_PASSWORD"):
        parser.error("Set ANDROID_HOME, NAGRAKSHA_KEYSTORE and NAGRAKSHA_STORE_PASSWORD")
    tools = Path(sdk) / "build-tools" / "34.0.0"
    signer = ["java", "-jar", tools / "lib/apksigner.jar"]
    aapt = tools / ("aapt.exe" if os.name == "nt" else "aapt")
    wrapper = root / ("gradlew.bat" if os.name == "nt" else "gradlew")
    subprocess.run([wrapper, ":app:testDebugUnitTest", ":app:lintRelease", ":app:assembleRelease"],
                   cwd=root, check=True, env={k: v for k, v in os.environ.items()
                                            if not k.startswith("NAGRAKSHA_")})
    apk = root / "app/build/outputs/apk/release/app-release-unsigned.apk"
    if not apk.is_file():
        raise FileNotFoundError(apk)
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as tmp:
        signed = Path(tmp) / "signed.apk"
        subprocess.run(signer + ["sign", "--ks", store, "--ks-key-alias", "nagraksha-release",
                                 "--ks-pass", "env:NAGRAKSHA_STORE_PASSWORD", "--out", signed, apk], check=True)
        report = subprocess.check_output(signer + ["verify", "--verbose", "--print-certs", signed], text=True)
        verify_signer(report, RELEASE_CERT)
        badging = subprocess.check_output([aapt, "dump", "badging", signed], encoding="utf-8")
        version, code = apk_version(badging, args.version)
        destination = output / f"NagRaksha-{version}.apk"
        manifest = {
            "version": version, "version_code": code, "built": datetime.now(timezone.utc).isoformat(),
            "apk": {"name": destination.name, "bytes": signed.stat().st_size,
                    "sha256": hashlib.sha256(signed.read_bytes()).hexdigest(), "signer_sha256": RELEASE_CERT},
            "git": {"commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
                    "dirty": bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=root))},
            "files": []
        }
        for name in ("docs/test_plan.md", "docs/consent_form.md", "docs/field-verification.md",
                     "data_licences.json", "WEEK1-2-INCOMPLETE.md"):
            src = root / name
            if src.is_file():
                shutil.copy2(src, output / src.name)
                manifest["files"].append(src.name)
        signed.replace(destination)
    (output / "submission_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
    (output / "README.md").write_text(
        f"# NagRaksha {version}\n\nInstall with `adb install -r {destination.name}`.\n\n"
        "Preview only. Clinical review and hospital verification are pending. "
        "The release app attaches photos without identifying snakes.\n\n"
        f"APK SHA-256 `{manifest['apk']['sha256']}`\n", encoding="utf8")
    print(f"Verified {destination}")


if __name__ == "__main__":
    main()
