import shutil
import subprocess
import sys


def tile(word):
    n = len(word)
    return "-" if n <= 4 else "=" if n <= 6 else "#"

def build_share_text(label, score, words, best_streak):
    marks = [tile(w) for w in words]
    rows = ["".join(marks[i:i + 10]) for i in range(0, len(marks), 10)]
    lines = [
        f"Gather the Words | {label}",
        f"Score {score} | Best streak {best_streak}",
        *rows,
    ]
    return "\n".join(lines)

def _clipboard_commands():
    if sys.platform == "darwin":
        return [["pbcopy"]]
    if sys.platform.startswith("win"):
        return [["clip"]]
    return [
        ["wl-copy"],
        ["xclip", "-selection", "clipboard"],
        ["xsel", "--clipboard", "--input"],
    ]

def copy_text(text):
    for cmd in _clipboard_commands():
        if shutil.which(cmd[0]) is None:
            continue
        try:
            subprocess.run(cmd, input=text.encode("utf-8"), check=True, timeout=2)
            return True
        except (subprocess.SubprocessError, OSError):
            continue
    return False
