import math
import re

SOURCE = re.compile(r"^\s*#*\s*(S[1-5])(?=\b|_)", re.IGNORECASE)


def main(chunks: list, minimum_score: float = 0.0) -> dict:
    """Dify Code node. Expects the Knowledge Retrieval node's result array."""
    if not math.isfinite(minimum_score) or not 0 <= minimum_score <= 1:
        raise ValueError("minimum_score must be between 0 and 1.")

    evidence = {}
    for chunk in chunks:
        if not isinstance(chunk, dict):
            continue
        content = chunk.get("content")
        if not isinstance(content, str) or not content.strip():
            continue
        metadata = chunk.get("metadata")
        metadata = metadata if isinstance(metadata, dict) else {}
        score = metadata.get("score")
        known_score = type(score) in (int, float) and math.isfinite(score)
        if minimum_score > 0 and (not known_score or score < minimum_score):
            continue

        candidates = (content, chunk.get("title"), metadata.get("document_name"))
        source = next((match[1].upper() for value in candidates
            if isinstance(value, str) and (match := SOURCE.match(value))), None)
        if source is None:
            continue
        rank = score if known_score else -1
        if source not in evidence or rank > evidence[source][0]:
            evidence[source] = (rank, content.strip())

    return {
        "has_evidence": int(bool(evidence)),
        "source_ids": list(evidence),
        "context": "\n\n".join(f"[{source}]\n{text}" for source, (_, text) in evidence.items()),
    }
