"""Shared disposition and review status for generated meeting artifacts."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


TERMINAL = {"passed", "failed", "passed by consent", "referred", "postponed", "no action passed"}


def action_kind(action: dict) -> str:
    summary = str(action.get("summary", "")).casefold()
    label = str(action.get("motion_label", "")).casefold()
    if re.search(r"\breconsider(?:ation|ed)?\b", summary):
        return "reconsideration"
    if label in {"main motion", "positive main motion"} and " as amended" in summary:
        return "disposition"
    if re.search(r"\bsubstitute\b", summary):
        return "substitute"
    if re.search(r"\b(?:motion to amend|amendment)\b", summary):
        return "amendment"
    if label == "consent agenda":
        return "consent"
    if label in {"main motion", "positive main motion", "refer"}:
        return "disposition"
    return "unclassified"


def disposition_label(actions: list[dict]) -> str:
    if not actions:
        return "No parsed action"
    official = [action for action in actions if action.get("source_provenance") == "official"]
    if not official:
        if all(action.get("source_provenance") == "accepted_unofficial" for action in actions):
            return "Unofficial vote evidence · Needs review"
        return "Source authority needs review"
    candidates = [
        action for action in official
        if action_kind(action) in {"consent", "disposition"}
        and action.get("status") in TERMINAL
    ]
    if len(candidates) != 1:
        return "Final disposition needs review"
    candidate = candidates[0]
    following = official[official.index(candidate) + 1:]
    if following:
        return "Final disposition needs review"
    status = candidate["status"]
    if any(
        action.get("source_provenance") == "accepted_unofficial"
        and action.get("status") in TERMINAL
        and action["status"] != status
        and {status, action["status"]} != {"passed", "passed by consent"}
        for action in actions
    ):
        return "Official and unofficial records differ · Needs review"
    count = candidate.get("vote_count")
    vote = f" ({count})" if count else ""
    return f"{status}{vote} · Official source · Parsed"


def evidence_revision(meeting_dir: Path) -> str:
    """Hash the manifest and its meeting-local, declared evidence files."""
    manifest = meeting_dir / "manifest.json"
    digest = hashlib.sha256(manifest.read_bytes())
    sources = json.loads(manifest.read_text(encoding="utf-8"))["sources"]
    root = meeting_dir.resolve()
    paths = {
        source[key] for source in sources
        for key in ("local_path", "text_path")
        if source.get(key) and (source.get("official") or source.get("accepted_unofficial"))
    }
    for name in sorted(paths):
        path = (root / name).resolve()
        digest.update(name.encode("utf-8"))
        relative = path.relative_to(root) if path.is_relative_to(root) else None
        if relative and not any(part.startswith(".") or part.casefold() == "private" for part in relative.parts):
            if path.is_file():
                digest.update(hashlib.sha256(path.read_bytes()).digest())
    for name in ("warrant-articles.json", "article-source-index.json",
                 "fincom-recommendations.json", "motions.json", "actions.json"):
        path = root / "working" / name
        if path.is_file() and path.resolve().is_relative_to(root / "working"):
            digest.update(name.encode("utf-8"))
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def review_statuses(meeting_dir: Path, review_file: Path | None) -> dict[str, str]:
    if review_file is None:
        return {}
    record = json.loads(review_file.read_text(encoding="utf-8"))
    manifest = json.loads((meeting_dir / "manifest.json").read_text(encoding="utf-8"))
    identifiers = {manifest["meeting_id"], *manifest.get("meeting_aliases", [])}
    if record["meeting_id"] not in identifiers:
        raise ValueError("Review ledger does not match this meeting.")
    current = record["source_revision"] == evidence_revision(meeting_dir)
    return {
        article: "Moderator reviewed" if current else "Source changed · Review required"
        for article, review in record["articles"].items()
        if review.get("status") == "confirmed" and review.get("reviewer") and review.get("reviewed_at")
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Print the current official evidence revision for a meeting.")
    parser.add_argument("meeting_dir", type=Path)
    args = parser.parse_args()
    print(evidence_revision(args.meeting_dir))


if __name__ == "__main__":
    main()
