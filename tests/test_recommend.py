"""Tests for recommend.py. The OpenAI call is always faked."""

import pytest

import recommend

RATED = [{"title": "Alien", "year": "1979", "stars": 5, "review": "Tense"},
         {"title": "Cats", "year": "2019", "stars": 1, "review": None}]


def test_build_prompt_mentions_movies_and_json():
    prompt = recommend.build_prompt(RATED)
    assert "Alien (1979): 5 out of 5" in prompt
    assert "Cats" in prompt and "JSON" in prompt and "five" in prompt


def test_get_recommendations_parses_code_fenced_json(fake_openai):
    recs = recommend.get_recommendations(RATED)
    assert len(recs) == 5
    assert recs[1]["title"] == "Moon"


def test_missing_key_raises(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(recommend.RecommendError, match="OPENAI_API_KEY is not set"):
        recommend.get_recommendations(RATED)


def test_bad_json_raises(fake_openai, monkeypatch):
    monkeypatch.setattr(recommend, "_call_model", lambda prompt: "Sure! Here are five films...")
    with pytest.raises(recommend.RecommendError):
        recommend.get_recommendations(RATED)