import re
from dataclasses import dataclass
from decimal import Decimal

_PART = re.compile(r"(\d+(?:\.\d+)?)\s*%\s*([A-Za-z][A-Za-z \-]*)")
_SYNONYMS = {"rpet": "recycled_polyester", "pet": "polyester"}


@dataclass(frozen=True)
class FibreShare:
    name: str  # as printed, e.g. "Recycled Cotton"
    percent: Decimal

    @property
    def key(self) -> str:
        """Matches an emission factor id, e.g. "recycled_cotton"."""
        words = re.findall(r"[a-z]+", self.name.lower())
        key = "_".join(w for w in words if w not in {"virgin", "conventional", "fibre", "fiber"})
        return _SYNONYMS.get(key, key)

    @property
    def recycled(self) -> bool:
        return self.key.startswith("recycled")


def parse_composition(text: str | None) -> list[FibreShare]:
    """Parse "60% Recycled Cotton, 40% Polyester" into shares."""
    return [FibreShare(name.strip(), Decimal(pct)) for pct, name in _PART.findall(text or "")]


def is_complete(shares: list[FibreShare]) -> bool:
    return bool(shares) and abs(sum(s.percent for s in shares) - 100) <= Decimal("0.5")
