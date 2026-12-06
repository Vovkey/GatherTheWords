from paths import resource_path

POINTS = {
    **dict.fromkeys("AEIOULNSTR", 1), **dict.fromkeys("DG", 2),
    **dict.fromkeys("BCMP", 3), **dict.fromkeys("FHVWY", 4),
    "K": 5, "J": 8, "X": 8, "Q": 10, "Z": 10,
}

def load_words(path=None):
    with open(path or resource_path("words.txt")) as f:
        words = (line.strip() for line in f)
        return {w.upper() for w in words if len(w) >= 3 and w.isalpha()}

WORDS = load_words()

def score_word(word):
    base = sum(POINTS[c] for c in word)
    return base * (len(word) - 2)

def streak_mult(streak):
    return 1 + 0.25 * min(streak, 8)
