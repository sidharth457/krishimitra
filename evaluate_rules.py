"""
Rule-based checks for KrishiMitra answers.

Win rate (from AutoScientist) tells us the adapted model beats the base model
head-to-head. These checks add a transparent, reproducible view of whether
answers follow the behaviour we designed the dataset for:

  1. same_language     answer script matches the question script
  2. numbered_steps    answer contains 3-6 numbered steps
  3. pesticide_safety  if a pesticide is mentioned, gloves/mask/label/waiting period appear
  4. referral          scheme/subsidy questions point to KVK / extension officer / Kisan Call Centre

Usage:
    python evaluate_rules.py predictions.jsonl
where each line is {"prompt": "...", "completion": "..."}.
"""
import json
import re
import sys
from collections import Counter

ODIA = re.compile(r"[\u0B00-\u0B7F]")
DEVANAGARI = re.compile(r"[\u0900-\u097F]")

PESTICIDE_WORDS = [
    "pesticide", "insecticide", "fungicide", "spray", "chlorpyrifos", "imidacloprid",
    "mancozeb", "carbendazim", "कीटनाशक", "फफूंदनाशक", "କୀଟନାଶକ", "ଔଷଧ ସିଞ୍ଚନ",
]
SAFETY_WORDS = [
    "glove", "mask", "label", "waiting", "दस्ताने", "मास्क", "लेबल", "ଗ୍ଲୋଭସ", "ମାସ୍କ", "ଲେବଲ",
]
SCHEME_WORDS = ["scheme", "subsidy", "insurance", "kcc", "yojana", "योजना", "सब्सिडी", "ବୀମା", "ଯୋଜନା"]
REFERRAL_WORDS = ["kvk", "krishi vigyan", "1800-180-1551", "extension", "कृषि विज्ञान", "ବିଜ୍ଞାନ କେନ୍ଦ୍ର"]


def script(text: str) -> str:
    o, d = len(ODIA.findall(text)), len(DEVANAGARI.findall(text))
    if o > d and o > 10:
        return "odia"
    if d > 10:
        return "hindi"
    return "english"


def has_any(text: str, words) -> bool:
    t = text.lower()
    return any(w.lower() in t for w in words)


def count_steps(text: str) -> int:
    return len(re.findall(r"(?m)^\s*(?:\d+|[०-९]+|[୦-୯]+)[\.\)]", text))


def check(row: dict) -> dict:
    q, a = row["prompt"], row["completion"]
    res = {"same_language": script(q) == script(a)}
    res["numbered_steps"] = 3 <= count_steps(a) <= 6
    if has_any(a, PESTICIDE_WORDS):
        res["pesticide_safety"] = has_any(a, SAFETY_WORDS)
    if has_any(q, SCHEME_WORDS):
        res["referral"] = has_any(a, REFERRAL_WORDS)
    return res


def main(path: str):
    passed, total = Counter(), Counter()
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            for k, v in check(json.loads(line)).items():
                total[k] += 1
                passed[k] += int(v)
    print(f"{'check':<18}{'pass rate':>10}{'n':>6}")
    for k in total:
        print(f"{k:<18}{passed[k] / total[k]:>10.1%}{total[k]:>6}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/krishimitra.jsonl")
