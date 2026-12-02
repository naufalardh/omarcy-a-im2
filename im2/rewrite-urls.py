#!/usr/bin/env python3
"""Rewrite OrchardLinux/omarchy-a release URLs to this fork's repository and update index.toml hashes."""
import hashlib
import pathlib
import re
import sys
import tomllib


def main():
    pub = pathlib.Path(sys.argv[1])
    repo = sys.argv[2]
    tag = sys.argv[3]
    old_base = f"https://github.com/OrchardLinux/omarchy-a/releases/download/{tag}/"
    new_base = f"https://github.com/{repo}/releases/download/{tag}/"

    release_toml = pub / "release.toml"
    text = release_toml.read_text()
    assert old_base in text, f"Expected {old_base} in {release_toml}"
    text = text.replace(old_base, new_base)
    release_toml.write_text(text)

    data = release_toml.read_bytes()
    new_bytes = len(data)
    new_sha = hashlib.sha256(data).hexdigest()

    index_toml = pub / "index.toml"
    idx = tomllib.loads(index_toml.read_text())
    old_bytes = idx["release"]["bytes"]
    old_sha = idx["release"]["sha256"]
    idx_text = index_toml.read_text()
    idx_text = idx_text.replace(old_base, new_base)
    idx_text = re.sub(rf'("?bytes"?\s*=\s*){old_bytes}\b', rf"\g<1>{new_bytes}", idx_text)
    idx_text = idx_text.replace(old_sha, new_sha)
    index_toml.write_text(idx_text)

    verified = tomllib.loads(index_toml.read_text())
    assert verified["release"]["url"] == new_base + "release.toml"
    assert verified["release"]["bytes"] == new_bytes
    assert verified["release"]["sha256"] == new_sha
    print(f"Rewrote release URLs to {new_base} (release.toml: {new_bytes} bytes, sha256 {new_sha})")


if __name__ == "__main__":
    main()
