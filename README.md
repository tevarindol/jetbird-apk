# JetBird APK builds

[![GoReleaser 2.20.7](https://img.shields.io/badge/GoReleaser-2.20.7-0969DA)](https://goreleaser.com/)
[![Android SDK 37.0](https://img.shields.io/badge/Android%20SDK-37.0-0969DA)](https://developer.android.com/tools)
[![Go 1.23.1](https://img.shields.io/badge/Go-1.23.1-0969DA)](https://go.dev/)

This repository builds and signs [JetBird](https://codeberg.org/bg443/JetBird) APKs for [GitHub Releases](https://github.com/tevarindol/jetbird-apk/releases).

JetBird is an unofficial, open-source NetBird client with its own native Android interface. JetBird lists SOCKS5 proxy mode, detailed peer information, and setup keys alongside SSO as differences from the [official NetBird Android client](https://github.com/netbirdio/android-client).

## How these APKs are built

This repo holds the build and release tools. The workflow clones the pinned JetBird release from Codeberg, checks out the NetBird submodule at the commit JetBird specifies, and builds it with JetBird's patches.

These APKs use this repository's signing key, so Android won't install them over an upstream build signed with a different key. We haven't compared the APKs byte for byte with upstream builds.

## Source review

| JetBird tag | JetBird commit | Pinned NetBird submodule |
| --- | --- | --- |
| [`v1.10.2`](https://codeberg.org/bg443/JetBird/releases/tag/v1.10.2) | [`a531698`](https://codeberg.org/bg443/JetBird/src/commit/a5316988d4eff960da2d37aa6b595c5c5a3bb4c1) | [`1cbd780`](https://github.com/netbirdio/netbird/tree/1cbd780bbed539a0e8bd2f62b201110f9f81ba8c) |

The review covered source code. It didn't include upstream's published APKs or runtime network testing.

## Build and release

The build job uploads five unsigned APKs as an Actions artifact that expires after one day. A separate GitHub-hosted job downloads them. Only the signing step gets the keystore secrets. It signs and verifies each APK with `apksigner`, then GoReleaser attaches the files to a draft release.

Set these GitHub Actions repository secrets:

| Secret | Value |
| --- | --- |
| `APK_KS` | Base64-encoded Android signing keystore |
| `APK_KS_ALIAS` | Signing key alias |
| `APK_KS_PASS` | Keystore password |

Use the same signing key for each build so Android can install updates over your previous builds.

On the default branch, open **Actions**, select **Build and draft JetBird release**, and click **Run workflow**. Check the draft for the ARM64, ARMv7, x86, x86-64, and universal APKs before you publish it manually.

To update JetBird, change `JETBIRD_TAG` and `JETBIRD_COMMIT` in [the workflow](.github/workflows/draft-jetbird-release.yml) to the upstream release tag and the commit it points to.

## License

The build scripts and CI configuration use dual licensing (`MIT OR Apache-2.0`). You can choose the [MIT License](LICENSE-MIT) or the [Apache License 2.0](LICENSE-APACHE).

JetBird is licensed separately under [GPL-3.0-or-later](https://codeberg.org/bg443/JetBird/src/commit/a5316988d4eff960da2d37aa6b595c5c5a3bb4c1/LICENCE.md). The APKs retain the applicable upstream licenses.
