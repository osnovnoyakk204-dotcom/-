# Unified referral rank thresholds used by both display logic and DB allowance calculations.
#
# Each entry: (min_referrals, rank_name, promo_allowance)
# Ordered descending so the first match wins.
RANK_THRESHOLDS = [
    (50, "Platinum", 15),
    (25, "Gold",      7),
    (10, "Silver",    3),
    ( 3, "Bronze",    1),
]

DEFAULT_RANK = "New"
DEFAULT_NEXT_THRESHOLD = 3
DEFAULT_ALLOWANCE = 0


def rank_from_count(n: int) -> tuple[str, int | None]:
    """Return (rank_name, next_threshold_or_None) for a referral count."""
    for i, (threshold, name, _) in enumerate(RANK_THRESHOLDS):
        if n >= threshold:
            return (name, None if i == 0 else RANK_THRESHOLDS[i - 1][0])
    return (DEFAULT_RANK, DEFAULT_NEXT_THRESHOLD)


def allowance_from_count(n: int) -> int:
    """Return the promo allowance for a referral count."""
    for threshold, _, allowance in RANK_THRESHOLDS:
        if n >= threshold:
            return allowance
    return DEFAULT_ALLOWANCE
