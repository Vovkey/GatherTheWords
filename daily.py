import random
from datetime import date


def make_rng(mode):
    if mode.seeded:
        seed = int(date.today().strftime("%Y%m%d"))
        return random.Random(seed), f"{mode.name} {date.today().isoformat()}"
    return random.Random(), mode.name
