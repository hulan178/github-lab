import argparse
import csv
import io
import json
from pathlib import Path
import re
import unicodedata
from urllib.error import URLError
from urllib.request import ProxyHandler, Request, build_opener

DEFAULT_NOTE = "采样率 8192 Hz，点数 2048，频率格间距 4 Hz。"
DEFAULT_REQUEST = "问频率格间距是多少，并给答案。"
LOCAL_URL = "http://127.0.0.1:11434"


def normalized(text):
    text = unicodedata.normalize("NFKC", text).casefold().strip().rstrip("。.!！")
    return re.sub(r"(?<=[0-9])\s+(?=[a-z])", "", re.sub(r"\s+", " ", text))


def has_fact(text, fact):
    key = normalized(fact)
    if not key:
        return False
    start = r"(?<![0-9a-z.−+\-])" if key[0] in "0123456789" else ""
    end = r"(?![0-9a-z])" if key[-1].isascii() and key[-1].isalnum() else ""
    return re.search(start + re.escape(key) + end, normalized(text)) is not None


def payload(model, note, request, expected=None):
    answer_schema = {"type": "string"}
    instruction = "根据资料写一道中文复习题。原样照抄资料里的数值和单位作为答案。输出指定的 JSON。"
    if expected is not None:
        if not normalized(expected) or not has_fact(note, expected):
            raise ValueError("预设答案必须有原文依据。")
        answer_schema["enum"] = [expected]
    return {
        "model": model, "stream": False, "keep_alive": 0,
        "format": {
            "type": "object",
            "properties": {"question": {"type": "string"}, "answer": answer_schema},
            "required": ["question", "answer"],
            "additionalProperties": False,
        },
        "messages": [
            {"role": "system", "content": instruction},
            {"role": "user", "content": f"根据以下资料，{request}{note}"},
        ],
        "options": {"temperature": 0, "seed": 42, "num_predict": 100, "num_ctx": 1024},
    }


def question_from_response(response, expected=None):
    if not response.get("done"):
        raise ValueError("Ollama 未返回完整回答。")
    obj = json.loads(response["message"]["content"])
    if not isinstance(obj, dict) or set(obj) != {"question", "answer"}:
        raise ValueError("回答字段与约定不符。")
    if any(not isinstance(value, str) or not value.strip() for value in obj.values()):
        raise ValueError("问题和答案必须是非空文本。")
    if expected is not None:
        if normalized(obj["answer"]) != normalized(expected):
            raise ValueError("模型答案与预设答案不一致。")
        if has_fact(obj["question"], expected):
            raise ValueError("题目透露了预设答案。")
        obj["answer"] = expected
    return obj


def load_cards(path):
    cards = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(cards, list) or not cards:
        raise ValueError("题组文件需要包含至少一张卡。")
    for index, card in enumerate(cards, 1):
        if not isinstance(card, dict) or set(card) != {"note", "request", "expected"}:
            raise ValueError(f"第 {index} 项需包含 note、request 和 expected。")
        if any(not isinstance(value, str) or not value.strip() for value in card.values()):
            raise ValueError(f"第 {index} 项的字段必须为非空文本。")
    return cards


def render_cards(cards, output_format):
    if output_format == "anki":
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer, delimiter="\t", lineterminator="\n")
        for question, note in cards:
            front = " ".join(question["question"].split())
            back = " ".join(f'{question["answer"]}　原文：{note}'.split())
            writer.writerow((front, back))
        return buffer.getvalue()
    return "\n\n".join(
        f"题目：{question['question']}\n答案：{question['answer']}\n原始资料：{note}"
        for question, note in cards
    )


def main():
    parser = argparse.ArgumentParser(description="用本机 Ollama 根据笔记生成复习题。")
    parser.add_argument("--model", default="qwen2.5:0.5b")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--notes", type=Path, help="一小段 UTF-8 原始笔记。")
    source.add_argument("--cards", type=Path, help="有原文、考点和预设答案的 JSON 题组。")
    parser.add_argument("--request", help="你想考的具体知识点。")
    parser.add_argument("--expected", help="需要出现在资料里的预设答案。")
    parser.add_argument("--format", choices=("text", "anki"), default="text")
    parser.add_argument("--output", type=Path, help="写入新的 UTF-8 文件。")
    args = parser.parse_args()
    if args.cards and (args.request is not None or args.expected is not None):
        parser.error("--cards 已经含有考点和答案。")
    client = build_opener(ProxyHandler({}))
    try:
        if args.cards:
            cards = load_cards(args.cards)
        else:
            note = args.notes.read_text(encoding="utf-8-sig").strip() if args.notes else DEFAULT_NOTE
            if not note:
                raise ValueError("笔记不能为空。")
            expected = args.expected
            if expected is None and args.notes is None and args.request is None:
                expected = "4 Hz"
            cards = [{"note": note, "request": args.request or DEFAULT_REQUEST, "expected": expected}]
        requests = [
            payload(args.model, card["note"], card["request"], card["expected"]) for card in cards
        ]
        for body in requests[:-1]:
            body["keep_alive"] = "2m"
        with client.open(f"{LOCAL_URL}/api/tags", timeout=10) as response:
            installed = json.load(response)["models"]
        if not any(model["name"] == args.model and not model.get("remote_host") for model in installed):
            raise ValueError(f"本机找不到已安装的模型 {args.model}。")
        results = []
        for index, (card, body) in enumerate(zip(cards, requests), 1):
            request = Request(
                f"{LOCAL_URL}/api/chat",
                data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            try:
                with client.open(request, timeout=120) as response:
                    result = question_from_response(json.load(response), card["expected"])
            except (URLError, OSError, ValueError, KeyError, TypeError) as error:
                raise ValueError(f"第 {index} 题：{error}") from error
            results.append((result, card["note"]))
        rendered = render_cards(results, args.format)
        if args.output:
            with args.output.open("x", encoding="utf-8", newline="") as stream:
                stream.write(rendered)
        else:
            print(rendered, end="" if args.format == "anki" else "\n")
    except (URLError, OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"出题失败：{error}") from None


if __name__ == "__main__":
    main()
