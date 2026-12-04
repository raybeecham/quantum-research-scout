"""Check a staged artifact against an independently reviewed public file allowlist.

The manifest is release policy, not the builder's generated inventory. It lives
outside the artifact. Extra files, missing files, links, disallowed text, and
unreviewed opaque content block release. Reports list file paths, not contents.
"""

import argparse
import hashlib
import html
import json
import os
import re
from pathlib import Path, PurePosixPath

RULES = {
    "localhost reference": re.compile(r"\b(?:localhost|127\.0\.0\.1|\[::1\])(?::\d+)?", re.I),
    "private workspace term": re.compile(
        r"(?<![\w])(?:questions|investigations|decisions|lab-config|lab-service)(?![\w])", re.I
    ),
    "pursuit recommendation or data": re.compile(r"\bpursuits?\b|\bbid\s*/\s*no.bid\b", re.I),
}
ESCAPED = re.compile(r"\\(?:u([0-9a-fA-F]{4})|x([0-9a-fA-F]{2}))")
HEX_DIGEST = re.compile(r"[a-f0-9]{64}")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate key in boundary policy")
        result[key] = value
    return result


def load_policy(public, manifest):
    if manifest.is_symlink() or manifest.resolve().is_relative_to(public.resolve()):
        raise ValueError("Boundary policy must be reviewed outside the staged artifact")
    policy = json.loads(manifest.read_text(encoding="utf-8"), object_pairs_hook=_unique_object)
    if (
        not isinstance(policy, dict)
        or set(policy) != {"version", "files"}
        or policy["version"] != 1
    ):
        raise ValueError("Invalid public boundary policy")
    files = policy["files"]
    if not isinstance(files, dict) or "index.html" not in files:
        raise ValueError("Policy must allowlist index.html")
    seen = set()
    for name, attributes in files.items():
        if (
            PurePosixPath(name).is_absolute()
            or any(part in {"", ".", ".."} for part in name.split("/"))
            or re.search(r'[\\:*?<>|"\x00-\x1f]', name)
            or name.casefold() in seen
        ):
            raise ValueError("Invalid or ambiguous path in boundary policy")
        seen.add(name.casefold())
        if not isinstance(attributes, dict) or set(attributes) - {"opaque", "sha256", "exceptions"}:
            raise ValueError("Invalid file entry in boundary policy")
        opaque = attributes.get("opaque", False)
        digest = attributes.get("sha256")
        exceptions = attributes.get("exceptions", [])
        if not isinstance(opaque, bool) or not isinstance(exceptions, list):
            raise ValueError("Invalid opaque flag or exceptions")
        if any(not isinstance(rule, str) or rule not in RULES for rule in exceptions):
            raise ValueError("Unknown exception in boundary policy")
        if (opaque or exceptions or digest is not None) and (
            not isinstance(digest, str) or not HEX_DIGEST.fullmatch(digest)
        ):
            raise ValueError("Opaque content and text exceptions require a reviewed SHA-256")
    return files


def _text(blob):
    for encoding in (
        ("utf-8-sig", "utf-16") if blob.startswith((b"\xff\xfe", b"\xfe\xff")) else ("utf-8-sig",)
    ):
        try:
            result = blob.decode(encoding)
        except UnicodeError:
            continue
        if "\0" not in result:
            return html.unescape(
                ESCAPED.sub(lambda match: chr(int(match[1] or match[2], 16)), result)
            )
    return None


def findings(public: Path, manifest: Path):
    if public.is_symlink() or not public.is_dir():
        raise ValueError("Public build must be a real directory")
    approved = load_policy(public, manifest)
    issues, actual = [], set()

    def report(file, reason):
        issues.append({"file": file, "reason": reason})

    def fail_walk(error):
        raise error

    for parent, directories, names in os.walk(public, followlinks=False, onerror=fail_walk):
        current = Path(parent)
        for directory in sorted(directories[:]):
            path = current / directory
            if path.is_symlink():
                report(path.relative_to(public).as_posix(), "symlink in public artifact")
                directories.remove(directory)
        for filename in sorted(names):
            path = current / filename
            name = path.relative_to(public).as_posix()
            actual.add(name)
            if path.is_symlink() or not path.is_file():
                report(name, "non-regular file in public artifact")
                continue
            policy = approved.get(name)
            if policy is None:
                report(name, "path not in reviewed allowlist")
                policy = {}
            blob = path.read_bytes()
            pinned = policy.get("sha256")
            matches = bool(pinned and hashlib.sha256(blob).hexdigest() == pinned)
            if pinned and not matches:
                report(name, "reviewed content hash changed")
            decoded = _text(blob)
            if decoded is None:
                if not (matches and policy.get("opaque")):
                    report(name, "opaque content not approved by hash")
                continue
            for reason, pattern in RULES.items():
                if pattern.search(decoded) and not (
                    matches and reason in policy.get("exceptions", [])
                ):
                    report(name, reason)

    for missing in sorted(set(approved) - actual):
        report(missing, "approved file missing from artifact")
    return sorted(issues, key=lambda item: (item["file"], item["reason"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    parser.add_argument("--allowlist", type=Path, required=True)
    args = parser.parse_args()
    try:
        issues = findings(args.artifact, args.allowlist)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Boundary check failed: {exc}\n")
    print(json.dumps({"public_boundary_passed": not issues, "findings": issues}, indent=2))
    raise SystemExit(bool(issues))
