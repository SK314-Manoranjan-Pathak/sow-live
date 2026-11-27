"""Domain vocabulary: Whisper hint prompt (short) and agent glossary (full)."""

from __future__ import annotations

import json

from .config import framework_file

WHISPER_PROMPT_WORDS = 120  # Whisper's prompt window is ~224 tokens; leave room


def _load() -> dict:
    return json.loads(framework_file("live", "glossary.json").read_text())


def select(context: str, extra: list[str] | None = None) -> tuple[list[dict], str]:
    """Pick glossary groups that match the call context. Returns (agent glossary, whisper prompt)."""
    g = _load()
    ctx = context.lower()
    chosen = [name for name, grp in g["groups"].items() if any(t in ctx for t in grp["triggers"])]
    if not chosen:  # most calls are BFSI or GenAI; default to both
        chosen = ["bfsi_lending", "aws_genai"]
    terms = [t for name in chosen for t in g["groups"][name]["terms"]]
    glossary = [{"term": x, "meaning": "added by SA"} for x in (extra or [])] + terms

    words, seen = [], set()
    for t in list(extra or []) + g["core"] + [x["term"] for x in terms]:
        if t.lower() not in seen:
            seen.add(t.lower())
            words.append(t)
    prompt_terms, count = [], 0
    for w in words:
        n = len(w.split())
        if count + n > WHISPER_PROMPT_WORDS:
            break
        prompt_terms.append(w)
        count += n
    return glossary, ", ".join(prompt_terms)


def glossary_text(glossary: list[dict]) -> str:
    lines = []
    for x in glossary:
        heard = f" (often heard as: {', '.join(x['heard_as'])})" if x.get("heard_as") else ""
        lines.append(f"- {x['term']}: {x.get('meaning', '')}{heard}")
    return "\n".join(lines)
