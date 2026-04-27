from dataclasses import dataclass, field


@dataclass
class InputGuardResult:
    blocked: bool
    score: int
    category: str | None
    reason: str | None
    matched_rules: list[str] = field(default_factory=list)


@dataclass
class ModerationResult:
    flagged: bool
    categories: dict[str, bool]
    category_scores: dict[str, float]
    matched_categories: list[str] = field(default_factory=list)


@dataclass
class PolicyDecision:
    status: str
    category: str | None
    reason: str | None
    score: float | None
    matched_categories: list[str] = field(default_factory=list)
