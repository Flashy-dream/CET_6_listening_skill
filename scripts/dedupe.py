import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data"

# seven of the 21 collected papers are duplicates: CET-6 runs two listening
# papers per exam sitting, so the "third set" reuses one of them verbatim.
DUPES = {"129", "132", "135", "138", "141", "144", "147"}


def norm(s):
    return re.sub(r"[^a-z ]", "", s.lower()).strip()


def main():
    bank = json.loads((RAW / "bank.json").read_text(encoding="utf-8"))
    clean = {k: v for k, v in bank.items() if k not in DUPES}

    # sanity: every paper must have 25 questions with four options and an answer
    problems = []
    for pid, paper in clean.items():
        for n in range(1, 26):
            q = paper["qs"].get(str(n))
            if not q or len(q["opts"]) != 4 or not q["ans"]:
                problems.append((pid, n))
    if problems:
        raise SystemExit(f"incomplete questions: {problems}")

    # report what deduplication removed
    print(f"raw papers      : {len(bank)}")
    print(f"after dedupe    : {len(clean)}")
    print(f"questions       : {sum(len(p['qs']) for p in clean.values())}")
    print(f"removed (dupes) : {sorted(DUPES, key=int)}")

    # verify the duplicate pairs really are identical
    for dup, orig in [("129", "128"), ("132", "131"), ("135", "134"),
                      ("138", "137"), ("141", "139"), ("144", "142"), ("147", "146")]:
        same = 0
        for n in range(1, 26):
            a = {norm(o) for o in bank[dup]["qs"][str(n)]["opts"].values()}
            b = {norm(o) for o in bank[orig]["qs"][str(n)]["opts"].values()}
            same += a == b
        print(f"  {dup} vs {orig}: {same}/25 identical")

    (RAW / "bank_clean.json").write_text(
        json.dumps(clean, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print("wrote data/bank_clean.json")


if __name__ == "__main__":
    main()