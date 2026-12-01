import csv
import io
import json
from pathlib import Path
import runpy
import unittest
from zipfile import ZIP_STORED, ZipFile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
QUIZ = runpy.run_path(str(ROOT / "ollama/quiz.py"))
GATE = runpy.run_path(str(ROOT / "dify/evidence_gate.py"))["main"]


class QuizTests(unittest.TestCase):
    def test_numeric_evidence_cannot_be_a_substring_of_another_number(self):
        for note in ("格间距是 14 Hz。", "格间距是 0.4 Hz。", "格间距是 −4 Hz。"):
            with self.subTest(note=note), self.assertRaises(ValueError):
                QUIZ["payload"]("qwen2.5:0.5b", note, "问间距", "4 Hz")
        body = QUIZ["payload"]("qwen2.5:0.5b", "间距４Ｈｚ", "问间距", "4 Hz")
        self.assertEqual(body["format"]["properties"]["answer"]["enum"], ["4 Hz"])

    def test_wrong_answers_and_questions_that_disclose_answers_are_rejected(self):
        for q, a in (("间距是多少？", "14 Hz"), ("4 Hz 是什么量？", "4 Hz")):
            response = {"done": True, "message": {"content": json.dumps({"question": q, "answer": a})}}
            with self.subTest(question=q), self.assertRaises(ValueError):
                QUIZ["question_from_response"](response, "4 Hz")

    def test_anki_output_is_two_columns_and_keeps_a_fact_for_review(self):
        cards = [({"question": "频率格间距是多少？", "answer": "4 Hz"}, "格间距 4 Hz。\n")]
        rows = list(csv.reader(io.StringIO(QUIZ["render_cards"](cards, "anki")), delimiter="\t"))
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(rows[0]), 2)
        self.assertIn("原文：格间距 4 Hz。", rows[0][1])


class EvidenceTests(unittest.TestCase):
    def test_gate_keeps_the_best_usable_chunk_for_each_source(self):
        result = GATE([
            {"title": "S1-frequency-grid.md", "content": "低分版本", "metadata": {"score": .4}},
            {"title": "S1-frequency-grid.md", "content": "Δf = Fs/N", "metadata": {"score": .9}},
            {"content": "# S3 · Hann 窗\n主瓣变宽", "metadata": {"score": .72}},
            {"title": "SQLite.md", "content": "与本单元无关", "metadata": {"score": .99}},
            {"title": "S5-decibel.md", "content": "分数不足", "metadata": {"score": .1}},
        ], .3)
        self.assertIs(type(result["has_evidence"]), int)
        self.assertEqual(result["has_evidence"], 1)
        self.assertEqual(result["source_ids"], ["S1", "S3"])
        self.assertEqual(result["context"], "[S1]\nΔf = Fs/N\n\n[S3]\n# S3 · Hann 窗\n主瓣变宽")

    def test_gate_refuses_empty_or_unscored_results_when_a_score_is_required(self):
        self.assertFalse(GATE([])["has_evidence"])
        self.assertEqual(
            GATE([{"title": "S1-frequency-grid.md", "content": "no score"}], .3),
            {"has_evidence": 0, "source_ids": [], "context": ""},
        )


class BookTests(unittest.TestCase):
    def test_answer_page_is_reachable_from_the_review(self):
        with ZipFile(ROOT / "reading/Le-message-de-22h17.epub") as book:
            self.assertEqual(book.infolist()[0].compress_type, ZIP_STORED)
            self.assertIsNone(book.testzip())
            namespace = {"x": "http://www.w3.org/1999/xhtml"}
            for filename in ("nav.xhtml", "review.xhtml"):
                doc = ET.fromstring(book.read("OEBPS/" + filename))
                links = [element.attrib["href"] for element in doc.findall(".//x:a", namespace)]
                self.assertIn("answers.xhtml", links)
            answers = book.read("OEBPS/answers.xhtml").decode()
            self.assertIn("22 h 17", answers)
            self.assertIn("Retour au carnet de lecture", answers)


if __name__ == "__main__":
    unittest.main()
