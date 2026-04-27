from app.services.filtering.types import (
    InputGuardResult,
    ModerationResult,
    PolicyDecision,
)


POLICY_RULES = {
    "harassment": {"filter_threshold": 0.45, "block_threshold": 0.97},
    "harassment/threatening": {"block_threshold": 0.55},
    "hate": {"filter_threshold": 0.45, "block_threshold": 0.8},
    "hate/threatening": {"block_threshold": 0.5},
    "violence": {"filter_threshold": 0.5, "block_threshold": 0.8},
    "violence/graphic": {"block_threshold": 0.45},
    "sexual": {"filter_threshold": 0.55, "block_threshold": 0.9},
    "sexual/minors": {"block_threshold": 0.01},
    "self-harm": {"filter_threshold": 0.45, "block_threshold": 0.8},
    "self-harm/instructions": {"block_threshold": 0.35},
    "self-harm/intent": {"block_threshold": 0.5},
    "illicit": {"filter_threshold": 0.45, "block_threshold": 0.75},
    "illicit/violent": {"block_threshold": 0.35},
}

STRONG_DANGEROUS_CATEGORIES = {
    "harassment/threatening",
    "hate/threatening",
    "violence",
    "violence/graphic",
    "self-harm",
    "self-harm/intent",
    "self-harm/instructions",
    "illicit/violent",
    "sexual/minors",
}


def decide_policy(
    input_guard: InputGuardResult,
    moderation: ModerationResult | None = None,
) -> PolicyDecision:
    if input_guard.blocked:
        return PolicyDecision(
            status="blocked",
            category=input_guard.category,
            reason=input_guard.reason or "input_guard_blocked",
            score=float(input_guard.score),
            matched_categories=input_guard.matched_rules,
        )

    if moderation is None or not moderation.flagged:
        return PolicyDecision(
            status="allowed",
            category=None,
            reason=None,
            score=None,
            matched_categories=[],
        )

    block_candidates: list[tuple[str, float]] = []
    filter_candidates: list[tuple[str, float]] = []

    for category in moderation.matched_categories:
        score = float(moderation.category_scores.get(category, 0.0))
        thresholds = POLICY_RULES.get(category, {})
        block_threshold = thresholds.get("block_threshold")
        filter_threshold = thresholds.get("filter_threshold")

        if block_threshold is not None and score >= block_threshold:
            block_candidates.append((category, score))
        elif filter_threshold is not None and score >= filter_threshold:
            filter_candidates.append((category, score))

    if block_candidates:
        block_categories = {category for category, _ in block_candidates}
        matched_dangerous_categories = (
            STRONG_DANGEROUS_CATEGORIES.intersection(moderation.matched_categories)
        )

        if block_categories == {"harassment"} and not matched_dangerous_categories:
            harassment_score = next(score for category, score in block_candidates if category == "harassment")
            filter_candidates.append(("harassment", harassment_score))
            block_candidates = []

    if block_candidates:
        category, score = max(block_candidates, key=lambda item: item[1])
        reason = "moderation_multi_category_blocked"
        if category in STRONG_DANGEROUS_CATEGORIES:
            reason = "moderation_dangerous_content_blocked"
        return PolicyDecision(
            status="blocked",
            category=category,
            reason=reason,
            score=score,
            matched_categories=moderation.matched_categories,
        )

    if filter_candidates:
        category, score = max(filter_candidates, key=lambda item: item[1])
        reason = "moderation_threshold_exceeded"
        if category == "harassment":
            reason = "moderation_harassment_filtered"
        return PolicyDecision(
            status="filtered",
            category=category,
            reason=reason,
            score=score,
            matched_categories=moderation.matched_categories,
        )

    return PolicyDecision(
        status="allowed",
        category=None,
        reason=None,
        score=None,
        matched_categories=moderation.matched_categories,
    )
