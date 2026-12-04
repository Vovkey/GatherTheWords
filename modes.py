from dataclasses import dataclass

from settings import ROUND_TIME, SPAWN_INTERVAL


@dataclass(frozen=True)
class Mode:
    key: str
    name: str
    blurb: str
    seeded: bool = False
    round_time: float = ROUND_TIME
    spawn_interval: float = SPAWN_INTERVAL
    enabled: bool = True

MODES = [
    Mode("daily", "Daily", "The same letters for everyone today", seeded=True),
    Mode("random", "Free play", "Fresh random letters every round"),
    Mode("blitz", "Blitz", "Coming soon", enabled=False),
]
