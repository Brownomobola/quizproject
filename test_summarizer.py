"""
Tests for summarizer.py

Run with:
    pytest test_summarizer.py -v
"""

import pytest
from summarizer_cli import (
    load_file,
    generate_summary,
    generate_quiz,
    ask_quiz
)


SAMPLE_TEXT = (
    "Artificial intelligence is transforming the world in profound ways. "
    "Machine learning models can now translate languages with impressive accuracy. "
    "Deep learning has revolutionized computer vision and natural language processing. "
    "Researchers continue to push the boundaries of what neural networks can achieve. "
    "Ethical considerations around AI deployment are becoming increasingly important."
)


def test_load_file(tmp_path):
    f = tmp_path / "sample.txt"
    f.write_text("hello world", encoding="utf-8")
    assert load_file(str(f)) == "hello world"


def test_generate_summary():
    summary = generate_summary(SAMPLE_TEXT, num_sentences=2)
    assert isinstance(summary, str)
    assert summary.strip()


def test_generate_quiz():
    quiz = generate_quiz(SAMPLE_TEXT, num_questions=3)
    assert isinstance(quiz, list)
    for item in quiz:
        assert isinstance(item, dict)
        assert "question" in item
        assert "answer" in item
        assert "_____" in item["question"]


def test_ask_quiz(monkeypatch):
    questions = [
        {"question": "Q1: _____", "answer": "Paris"},
        {"question": "Q2: _____", "answer": "100"},
    ]
    answers = iter(["Paris", "100"])
    monkeypatch.setattr("builtins.input", lambda *_: next(answers))
    monkeypatch.setattr("summarizer_cli.random.shuffle", lambda x: None)

    assert ask_quiz(questions) == "You scored 2/2."
