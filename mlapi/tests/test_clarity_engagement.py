"""
Unit tests for the Clarity and Engagement review-screen metrics.
Run from mlapi/: python -m pytest tests/test_clarity_engagement.py
"""

from schemas.audio import SentimentAnalysisResult, SentimentResult
from tasks.helpers.competency_feedback import (
    split_transcript,
    parse_duration_seconds,
    estimate_candidate_speaking_minutes,
    _analyze_communication_clarity,
    _analyze_engagement,
    generate_clarity_and_engagement,
)
from tasks.helpers.constants import MAX_CLARITY_SCORE, MAX_ENGAGEMENT_SCORE, INTERVIEWER_WPM


def _distinct_words(n):
    """n distinct alphabetic, non-stopword words (e.g. 'wordab', 'wordac', ...)."""
    letters = "abcdefghijklmnopqrstuvwxyz"
    return " ".join("word" + letters[i // 26] + letters[i % 26] for i in range(n))


def _sentiments(*labels):
    return [SentimentResult(text="x", sentiment=label, confidence=0.9) for label in labels]


# ---------- transcript / duration helpers ----------

def test_split_transcript_separates_speakers():
    transcript = "\nInterviewer: Tell me about yourself.\n\nKarlo Medina: I am a CS student.\n\nInterviewer: Great.\n"
    candidate, interviewer = split_transcript(transcript)
    assert candidate == "I am a CS student."
    assert interviewer == "Tell me about yourself. Great."


def test_split_transcript_handles_list_empty_and_unlabelled():
    assert split_transcript(None) == ("", "")
    candidate, interviewer = split_transcript(["Interviewer: Hi", "User: Hello there"])
    assert (candidate, interviewer) == ("Hello there", "Hi")
    # long text with a colon is not mistaken for a speaker label
    candidate, _ = split_transcript("The result was this: we shipped it early")
    assert candidate == "The result was this: we shipped it early"


def test_parse_duration_seconds():
    assert parse_duration_seconds("5m 30s") == 330
    assert parse_duration_seconds("0m 45s") == 45
    assert parse_duration_seconds("2m") == 120
    assert parse_duration_seconds(90) == 90
    assert parse_duration_seconds(None) == 0
    assert parse_duration_seconds("garbage") == 0


def test_speaking_time_subtracts_interviewer_and_is_bounded():
    interviewer_text = " ".join(["word"] * INTERVIEWER_WPM)  # ~1 minute of interviewer speech
    assert estimate_candidate_speaking_minutes(240, interviewer_text) == 3.0
    # interviewer talks longer than the session -> falls back to minimum share
    assert estimate_candidate_speaking_minutes(60, interviewer_text * 5) == 0.5
    assert estimate_candidate_speaking_minutes(0, "") == 0.5


# ---------- clarity ----------

def test_clarity_optimal_pacing_gets_full_score():
    result = _analyze_communication_clarity(" ".join(["word"] * 135), 1.0)
    assert result.score == MAX_CLARITY_SCORE
    assert "135 WPM" in result.evaluation


def test_clarity_penalizes_slow_and_fast():
    slow = _analyze_communication_clarity(" ".join(["word"] * 100), 1.0)  # 20 below min
    fast = _analyze_communication_clarity(" ".join(["word"] * 180), 1.0)  # 30 above max
    assert slow.score == 8.0 and "slow" in slow.evaluation
    assert fast.score == 7.0 and "fast" in fast.evaluation


def test_clarity_never_negative_and_handles_silence():
    assert _analyze_communication_clarity(" ".join(["w"] * 1000), 1.0).score == 0
    silent = _analyze_communication_clarity("", 2.0)
    assert silent.score == 0 and "couldn't detect" in silent.evaluation


# ---------- engagement ----------

RICH_TEXT = _distinct_words(50)


def test_engagement_expressive_and_rich_vocabulary_is_max():
    result = _analyze_engagement(_sentiments("POSITIVE", "NEGATIVE", "NEUTRAL"), RICH_TEXT)
    assert result.score == MAX_ENGAGEMENT_SCORE
    assert "67%" in result.evaluation


def test_engagement_monotone_is_penalized():
    result = _analyze_engagement(_sentiments(*["NEUTRAL"] * 10), "")
    assert result.score == 2.5
    assert "flat" in result.evaluation


def test_engagement_without_sentiment_data_still_scores_vocabulary():
    result = _analyze_engagement([], RICH_TEXT)
    assert result.score == 8.0  # base 5 + full vocabulary bonus 3
    assert "wasn't available" in result.evaluation


def test_engagement_ignores_stopwords_and_short_words():
    filler_only = "I think that this is really just like what we did and so on " * 10
    result = _analyze_engagement([], filler_only)
    assert result.score == 5.0
    assert "0 distinct substantive words" in result.evaluation


# ---------- end to end ----------

def test_generate_clarity_and_engagement_shape():
    candidate_answer = _distinct_words(260)
    transcript = f"Interviewer: Tell me about a project.\nKarlo: {candidate_answer}\n"
    sentiment = SentimentAnalysisResult(sentiment_analysis=_sentiments("POSITIVE", "NEUTRAL"))
    scores = generate_clarity_and_engagement(transcript, "2m 0s", sentiment)

    assert set(scores) == {"clarity", "engagement"}
    for metric in scores.values():
        assert isinstance(metric["score"], int)
        assert 0 <= metric["score"] <= 10
        assert metric["summary"]
    assert scores["engagement"]["score"] == 10


def test_generate_clarity_and_engagement_with_missing_data():
    scores = generate_clarity_and_engagement(None, None, None)
    assert scores["clarity"]["score"] == 0
    assert scores["engagement"]["score"] == 5
