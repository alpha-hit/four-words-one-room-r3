"""Four Words, One Room, final round: the eulogy blurt.

At a funeral, the speaker stands to praise the dead man and lets
slip, mid-sentence, that the man owed him money. He covers it with
praise and only makes the room colder: the widow stops crying.

The program builds that one spoken line out of its own source. Its
total line count is the mourners in the room. Its comment lines,
counted with the tokenizer, are how many times the slip was
repeated, spelled out as a speaker would say it. Its top-level
function definitions, counted with the syntax tree, prove it is a
real program and not a pasted line. The finished line is one
sentence of at most 140 characters, written to entry.txt under
$MAKEFUN_OUTPUT_DIR when that is set.
"""

import ast
import os
import tokenize

WORDS = ("zero", "one", "two", "three", "four", "five", "six",
         "seven", "eight", "nine", "ten")


def spell(count):
    """Say a small number the way a speaker would say it."""
    return WORDS[count] if 0 <= count < len(WORDS) else str(count)


# measuring the file itself
def source_lines(path):
    """Count every line of this file: the mourners in the room."""
    with open(path, encoding="utf-8") as handle:
        return sum(1 for _ in handle)


def comment_lines(path):
    """Count the comment lines: how often the slip was repeated."""
    with open(path, "rb") as handle:
        tokens = tokenize.tokenize(handle.readline)
        return sum(1 for tok in tokens if tok.type == tokenize.COMMENT)


def function_defs(path):
    """Count top-level defs with the syntax tree."""
    with open(path, encoding="utf-8") as handle:
        tree = ast.parse(handle.read())
    return sum(1 for node in tree.body
               if isinstance(node, ast.FunctionDef))


# stitching and checking the line
def build_line(mourners, repeats):
    """Stitch the blurt from the numbers the file measured."""
    return (
        f"I just told {mourners} mourners he owed me forty bucks"
        f" \u2014 I mean, he was a saint \u2014 {repeats} times,"
        " and the widow stopped crying."
    )


def validate(line, mourners, repeats, defs):
    """The line has to survive on its own, as spoken, in a room."""
    faults = []
    if "\n" in line:
        faults.append("line must be a single line")
    if len(line) > 140:
        faults.append(f"line is {len(line)} chars, over 140")
    if len(line.split()) > 32:
        faults.append(f"line is {len(line.split())} words, over 32")
    if "mourners" not in line:
        faults.append("the room is not visible in the line")
    if str(mourners) not in line:
        faults.append("the headcount is missing from the line")
    if repeats not in line:
        faults.append("the repeat count is missing from the line")
    if " \u2014 I mean, " not in line:
        faults.append("no mid-sentence correction in the line")
    if not line.endswith("stopped crying."):
        faults.append("the regret does not land at the end")
    if defs < 5:
        faults.append("too few functions to be a real program")
    if faults:
        raise SystemExit("bad line: " + "; ".join(faults))


# running it
def main():
    """Measure this file, speak the line, write entry.txt."""
    here = os.path.abspath(__file__)
    mourners = source_lines(here)
    repeats = spell(comment_lines(here))
    defs = function_defs(here)
    line = build_line(mourners, repeats)
    validate(line, mourners, repeats, defs)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        target = os.path.join(out_dir, "entry.txt")
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(line + "\n")
        with open(target, encoding="utf-8") as handle:
            assert handle.read().strip() == line
    print(line)
    print(f"({len(line)} chars, {len(line.split())} words)")


if __name__ == "__main__":
    main()
