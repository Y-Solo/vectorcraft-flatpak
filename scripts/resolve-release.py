#!/usr/bin/env python3
"""Resolve the latest stable VectorCraft release and its linux-x86_64 tarball."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import re
import sys
import urllib.request

REPO = "storytold/vectorcraft"
VERSION_FILE = pathlib.Path("VERSION")


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "vectorcraft-flatpak-updater", "Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def main() -> int:
    releases = json.loads(fetch(f"https://api.github.com/repos/{REPO}/releases?per_page=20"))
    candidates = []
    for rel in releases:
        if rel.get("draft") or rel.get("prerelease"):
            continue
        tag = rel.get("tag_name", "").lstrip("vV")
        if not re.fullmatch(r"\d+(?:\.\d+)+", tag):
            continue
        candidates.append((tuple(int(p) for p in tag.split(".")), rel))
    if not candidates:
        print("No stable VectorCraft release found", file=sys.stderr)
        return 1
    _, rel = max(candidates, key=lambda item: item[0])
    version = rel["tag_name"].lstrip("vV")
    name = f"vectorcraft-{version}-linux-x86_64.tar.gz"
    asset = next((a for a in rel.get("assets", []) if a["name"] == name), None)
    if asset is None:
        print(f"{rel['tag_name']} has no {name}", file=sys.stderr)
        return 1

    url = asset["browser_download_url"]
    size = int(asset["size"])
    digest = asset.get("digest") or ""
    if digest.startswith("sha256:"):
        sha256 = digest.split(":", 1)[1]
    else:
        print("No GitHub digest; downloading tarball to hash", file=sys.stderr)
        h = hashlib.sha256()
        req = urllib.request.Request(url, headers={"User-Agent": "vectorcraft-flatpak-updater"})
        with urllib.request.urlopen(req, timeout=900) as r:
            for chunk in iter(lambda: r.read(1 << 20), b""):
                h.update(chunk)
        sha256 = h.hexdigest()

    changed = bool(os.environ.get("FORCE")) or not VERSION_FILE.exists() or VERSION_FILE.read_text().strip() != version
    print(f"Latest VectorCraft {version} ({rel.get('published_at', '')[:10]})")
    print(f"url={url}")
    print(f"sha256={sha256} size={size}")
    out = os.environ.get("GITHUB_OUTPUT")
    lines = [f"version={version}", f"url={url}", f"sha256={sha256}", f"changed={'true' if changed else 'false'}"]
    if out:
        with open(out, "a") as f:
            f.write("\n".join(lines) + "\n")
    else:
        print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
