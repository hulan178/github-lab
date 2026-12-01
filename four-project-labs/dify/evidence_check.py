import argparse
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parent
TERMS = {
    "S1": r"频率格间距|频点间距|记录时长|δf",
    "S2": r"频谱泄漏|频域泄漏|(?<![0-9])302\s*hz",
    "S3": r"(?<![a-z])hann(?![a-z])|旁瓣|主瓣",
    "S4": r"单边谱|单边幅度谱|直流格|奈奎斯特格",
    "S5": r"分贝|log\s*10|(?:幅度|电平)[^？?。]*(?<![a-z])db(?![a-z])",
}


def retrieve(question, documents):
    key = unicodedata.normalize("NFKC", question).casefold()
    return [
        {"id": source, "evidence": documents[source]}
        for source, pattern in TERMS.items()
        if re.search(pattern, key)
    ]


def load_docs():
    return {
        path.stem.split("-", 1)[0]: path.read_text(encoding="utf-8").strip()
        for path in sorted((ROOT / "knowledge").glob("S*.md"))
    }


def main():
    parser = argparse.ArgumentParser(description="Exercise the local evidence-and-refusal rules.")
    parser.add_argument("question", nargs="?")
    args = parser.parse_args()
    docs = load_docs()
    if args.question is not None:
        matches = retrieve(args.question, docs)
        if not matches:
            print("目前资料没有覆盖这个问题。")
        for match in matches:
            print(match["evidence"])
        return

    cases = json.loads((ROOT / "qa_cases.json").read_text(encoding="utf-8"))
    for case in cases:
        actual = [match["id"] for match in retrieve(case["question"], docs)]
        if actual != case["expected"]:
            raise SystemExit(f"{case['question']}: expected {case['expected']}, got {actual}")
        print(f"{case['question']}  {', '.join(actual) or '资料未覆盖'}")
    print(f"{len(cases)}/{len(cases)} cases passed")


if __name__ == "__main__":
    main()
