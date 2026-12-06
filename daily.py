import random
from datetime import date


def label_for(mode):
    if mode.seeded:
        return f"{mode.name} {date.today().isoformat()}"
    return mode.name

def make_rng(mode):
    if mode.seeded:
        seed = int(date.today().strftime("%Y%m%d"))
        return random.Random(seed), label_for(mode)
    return random.Random(), label_for(mode)
