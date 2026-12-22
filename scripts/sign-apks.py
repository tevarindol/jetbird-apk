import base64
import os
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile


ABIS = ("arm64-v8a", "armeabi-v7a", "universal", "x86", "x86_64")


def require_env(name):
    value = os.environ.get(name)
    if not value:
        raise ValueError(f"Missing {name}")
    return value


def sign_apks():
    apk_dir = Path(require_env("APK_DIR"))
    expected_apks = [apk_dir / f"JetBird-{abi}-release.apk" for abi in ABIS]
    expected_names = {apk.name for apk in expected_apks}
    found_names = {apk.name for apk in apk_dir.glob("*.apk")}
    if found_names != expected_names:
        missing = ", ".join(sorted(expected_names - found_names)) or "none"
        unexpected = ", ".join(sorted(found_names - expected_names)) or "none"
        raise ValueError(f"Missing APKs: {missing}; unexpected APKs: {unexpected}")
    for apk in expected_apks:
        if apk.is_symlink() or not apk.is_file():
            raise ValueError(f"Expected a regular APK file at {apk}")

    alias = require_env("APK_KS_ALIAS")
    password = require_env("APK_KS_PASS")
    encoded = require_env("APK_KS").replace("\n", "")
    del os.environ["APK_KS"]
    del os.environ["APK_KS_PASS"]
    key = base64.b64decode(encoded, validate=True)
    if not key:
        raise ValueError("APK_KS contains an empty keystore")

    sign_env = {**os.environ, "APK_KS_PASS": password}
    apksigner = Path(require_env("ANDROID_HOME")) / "build-tools/34.0.0/apksigner"
    runner_temp = require_env("RUNNER_TEMP")
    with NamedTemporaryFile(dir=runner_temp, prefix="jetbird-keystore-") as keystore:
        keystore.write(key)
        keystore.flush()

        sign_command = [
            apksigner,
            "sign",
            "--ks", keystore.name,
            "--ks-key-alias", alias,
            "--ks-pass", "env:APK_KS_PASS",
            "--v4-signing-enabled", "false",
        ]
        for apk in expected_apks:
            subprocess.run([*sign_command, apk], check=True, env=sign_env)
            subprocess.run([apksigner, "verify", "--verbose", apk], check=True)


if __name__ == "__main__":
    try:
        sign_apks()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"APK signing failed: {error}")
