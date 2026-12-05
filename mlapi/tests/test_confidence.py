import pytest
from schemas.audio import SentimentAnalysisResult, SentimentResult
from tasks.helpers.competency_feedback import (
    _analyze_confidence, _count_confidence_markers, generate_competency_feedback,
)

@pytest.mark.parametrize('text, seconds, expected', [
    ('I completed the project.', 60, 10),
    ('Um, I think we finished.', 60, 9.2),
    ('Um, uh, maybe I guess we finished.', 60, 6.8),
    ('um ' * 100, 60, 0),
    ('Um, uh, maybe I guess we finished.', 120, 9.2),
])
def test_confidence_rates(text, seconds, expected):
    assert _analyze_confidence(text, seconds).score == expected

@pytest.mark.parametrize('seconds', [None, 0, -1, float('nan'), float('inf'), True])
def test_invalid_time(seconds):
    assert _analyze_confidence('I finished.', seconds).score is None

@pytest.mark.parametrize('text', ['', '   ', '...'])
def test_missing_text(text):
    assert _analyze_confidence(text, 60).score is None

def test_word_boundaries_and_ambiguous_like():
    assert _count_confidence_markers('I like music. Umbrella. UM! I THINK so.') == {'filler_words': 1, 'hedge_phrases': 1}

def test_raw_transcript_not_llm_text():
    sentiment = SentimentAnalysisResult(sentiment_analysis=[SentimentResult(text='I finished.', sentiment='POSITIVE', confidence=0.9)])
    args = dict(candidate_transcript='I finished.', candidate_speaking_seconds=60)
    assert generate_competency_feedback(sentiment, **args, raw_candidate_transcript='Um, uh, maybe I guess we finished.').confidence.score == 6.8
    assert generate_competency_feedback(sentiment, **args).confidence.score is None
