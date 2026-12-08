"""Publish only the exact public files emitted by the dashboard build."""

import hashlib
import json
import shutil
from pathlib import Path, PurePosixPath

MANIFEST = ".publication-manifest.json"
PRIVATE_DASHBOARD_FIELDS = frozenset(
    {
        "bid_no_bid",
        "claim_ledger",
        "decision_center",
        "evidence_review",
        "intelligence_changes",
        "procurement_intelligence",
        "pursuits",
        "strategic_forecasts",
        "temporal_intelligence",
    }
)
_PRIVATE_PATH_NAMES = (PRIVATE_DASHBOARD_FIELDS - {"evidence_review"}) | {
    "private_sam_monitor",
    "private_sam",
}


def _verify_public_file(name, path):
    # An accidentally listed local artifact is not authorized by the manifest.
    for part in PurePosixPath(name).parts:
        normalized = part.lower().replace("-", "_")
        stem = normalized.split(".", 1)[0]
        if stem in _PRIVATE_PATH_NAMES or stem.startswith(("private_sam_", "private_sam_monitor_")):
            raise ValueError(f"Private artifact cannot be published: {name}")
    if not name.startswith("data/") or path.suffix != ".json":
        return
    data = json.loads(path.read_text(encoding="utf-8"))

    def check(node):
        if isinstance(node, dict):
            if PRIVATE_DASHBOARD_FIELDS.intersection(node):
                raise ValueError(f"Private dashboard fields cannot be published: {name}")
            for value in node.values():
                check(value)
        elif isinstance(node, list):
            for value in node:
                check(value)

    check(data)
    if name in {"data/index.json", "data/dashboard.json"} and data.get("audience") != "public":
        raise ValueError(f"Public dashboard audience missing: {name}")


def _public_file(root, name):
    if not isinstance(name, str) or not name or any(c in name for c in ("\\", ":")):
        raise ValueError("Invalid publication file path")
    relative = PurePosixPath(name)
    if relative.is_absolute() or any(part in {".", ".."} for part in name.split("/")):
        raise ValueError("Invalid publication file path")
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"Missing or unsafe publication file: {name}")
    return path


def write_publication_manifest(output, files, build_id, *, audience="local"):
    root = Path(output).resolve()
    entries = {}
    for name in sorted(set(files)):
        source = _public_file(root, name)
        if audience == "public":
            _verify_public_file(name, source)
        entries[name] = hashlib.sha256(source.read_bytes()).hexdigest()
    (root / MANIFEST).write_text(
        json.dumps(
            {"version": 1, "build_id": build_id, "audience": audience, "files": entries},
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def package_publication(site, destination, *, require_public=False):
    """Verify all files before copying to a new, non-overwriting destination."""
    root, output = Path(site).resolve(), Path(destination).resolve()
    manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    entries = manifest.get("files")
    if manifest.get("version") != 1 or not isinstance(entries, dict) or not entries:
        raise ValueError("Invalid publication manifest")
    audience = manifest.get("audience")
    if require_public and audience != "public":
        raise ValueError("Pages packaging requires an explicit public-mode build")
    if output.exists() or output == root or output in root.parents or output.is_relative_to(root):
        raise ValueError("Publication destination must be a new directory outside the preview")
    verified = []
    for name, expected in entries.items():
        source = _public_file(root, name)
        if audience == "public":
            _verify_public_file(name, source)
        if hashlib.sha256(source.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Publication file changed after build: {name}")
        verified.append((name, source))
    output.mkdir(parents=True)
    for name, source in verified:
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    return {"build_id": manifest["build_id"], "files": len(verified), "output": str(output)}
