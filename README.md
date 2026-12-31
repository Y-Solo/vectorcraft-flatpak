# VectorCraft Flatpak — personal repository, auto-updated from GitHub releases

This repository repackages the official VectorCraft Linux release tarball as a
Flatpak and publishes it as a personal Flatpak repository on GitHub Pages.

## Why this repository exists

VectorCraft (`storytold/vectorcraft`, Apache-2.0) is an open-source,
Illustrator-style vector editor written in Rust. It publishes binaries on
GitHub Releases (including a `.flatpak` bundle), but there is no public Flatpak
remote that `flatpak update` can subscribe to. The user wanted:

- a **Flatpak** of VectorCraft, built from the **official release binaries**;
- **automatic updates** handled by Bluefin's `uupd` (`flatpak update --user`).

A scheduled GitHub Actions workflow checks the latest stable GitHub release
once a day. When the version changes, it downloads the official
`vectorcraft-<version>-linux-x86_64.tar.gz` (SHA-256 verified against the GitHub
asset digest), repackages it with the upstream Flatpak bundle manifest, signs a
Flatpak repository with a dedicated GPG key and deploys it to GitHub Pages.

This repository is not affiliated with VectorCraft and is not published on
Flathub.

## Trust chain

| Item | Who controls it / what is verified |
|---|---|
| Application code | Official `vectorcraft-<version>-linux-x86_64.tar.gz` from `github.com/storytold/vectorcraft/releases`, SHA-256 verified before use. |
| Flatpak manifest | Upstream `packaging/linux/flatpak/ai.storyteller.vectorcraft.bundle.yml` (copied into this repository, Apache-2.0). |
| Repository signature | Dedicated GPG key; private key only in GitHub Actions secrets (`GPG_PRIVATE_KEY`, `GPG_KEY_ID`); public key in `vectorcraft.flatpakrepo`. |
| Hosting | GitHub Pages. |

The upstream Finish-args are kept (GPU, Wayland/X11, CUPS, network for update
checks, `xdg-pictures`, font access; see the manifest). VectorCraft is still
alpha software.

## Install

```bash
flatpak remote-add --user --if-not-exists vectorcraft \
  https://y-solo.github.io/vectorcraft-flatpak/vectorcraft.flatpakrepo
flatpak install --user vectorcraft ai.storyteller.vectorcraft
```

Automatic updates are handled by `uupd` (`flatpak update --user`). Manual
update:

```bash
flatpak update --user ai.storyteller.vectorcraft
```
