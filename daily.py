import random
import sys
from datetime import date


def make_rng():
    if "--random" in sys.argv:
        return random.Random(), "Free play"
    seed = int(date.today().strftime("%Y%m%d"))
    return random.Random(seed), f"Daily {date.today().isoformat()}"
