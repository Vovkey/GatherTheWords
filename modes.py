from dataclasses import dataclass

from settings import ROUND_TIME, SPAWN_INTERVAL, STREAK_WINDOW


@dataclass(frozen=True)
class Mode:
    key: str
    name: str
    blurb: str
    seeded: bool = False
    round_time: float = ROUND_TIME
    spawn_interval: float = SPAWN_INTERVAL
    time_per_point: float = 0.5
    streak_window: float = STREAK_WINDOW
    enabled: bool = True

MODES = [
    Mode("daily", "Daily", "The same letters for everyone today", seeded=True),
    Mode("random", "Free play", "Fresh random letters every round"),
    Mode("blitz", "Blitz", "30 seconds, fast letter, short streaks",
        round_time=30, spawn_interval=0.5, time_per_point=0.25, streak_window=3.0),
]
