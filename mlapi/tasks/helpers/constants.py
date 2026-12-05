AUDIO_EMOTION_POINTS = {"NEGATIVE": -2, "NEUTRAL": 1, "POSITIVE": 2}
OVERALL_AUDIO_POINTS = {"NEGATIVE": 0, "NEUTRAL": 5, "POSITIVE": 10}


# Filler words and hedge phrases for confidence analysis (should be mutually exclusive sets and lowercase)
FILLER_WORDS = {"um", "uh", "er", "ah", "like", "you know", "i mean"}
HEDGE_PHRASES = {"i think", "maybe", "sort of", "kind of", "i guess", "probably"}
FILLER_HEDGE_BUFF = 2 # how many filler/hedge words can be used per minute without losing points
FILLER_HEDGE_SENS = 0.8 # how much of a point is deducted for every filler/hedge word used, e.g. if the initial score was 10 and the FILLER_HEADGE_BUFF was 2 then 4 filler/hedge words used per minute would make the score 10 - (4-2) * 0.8 = 8.4
FILLER_WEIGHT = 2 # magnitude for each filler word used
HEDGE_WEIGHT = 1 # magnitude for each hedge phrase used
MAX_CONFIDENCE_SCORE = 10 # base score for user's confidence
MAX_CLARITY_SCORE = 10 # base score for user's communication clarity
MIN_OPTIMAL_WPM = 120 # minimum words per minute for optimal pacing 
MAX_OPTIMAL_WPM = 150 # maximum words per minute for optimal pacing
WPM_PENALTY = 0.1 # points deducted per WPM outside optimal range
MAX_ENGAGEMENT_SCORE = 10 # base score for user's engagement
BASE_ENGAGEMENT_SCORE = MAX_ENGAGEMENT_SCORE / 2 # initial score for engagement before adjustments
MONOTONE_PENALTY = BASE_ENGAGEMENT_SCORE / 2 # points deducted for completely monotone speech
MIN_SENTIMENT_VARIETY_RATIO = 0.2 # minimum ratio of non-neutral sentiment segments to total segments to avoid monotone penalty
SENTIMENT_VARIETY_BONUS_RATIO = 0.35 # ratio of non-neutral sentiment segments to total segments for full sentiment variety bonus
VOCABULARY_BONUS_LIMIT = int(MAX_ENGAGEMENT_SCORE / 3) # max points gained for using varied, substantive vocabulary
SENTIMENT_BONUS_LIMIT = int(MAX_ENGAGEMENT_SCORE / 4) # max points gained for non-neutral sentiment 
VOCABULARY_FOR_FULL_BONUS = 40 # distinct substantive words needed to earn the full vocabulary bonus
MIN_SUBSTANTIVE_WORD_LENGTH = 4 # words shorter than this are not counted as substantive vocabulary

# Transcript parsing / speaking-time estimation for clarity (pacing) analysis
INTERVIEWER_SPEAKER_LABEL = "interviewer" # speaker label the avatar's lines are prefixed with in the transcript (lowercase)
INTERVIEWER_WPM = 150 # assumed speaking rate of the AI interviewer, used to subtract its talk time from the session duration
MIN_CANDIDATE_TIME_SHARE = 0.25 # lower bound on the share of the session attributed to the candidate speaking
MIN_SPEAKING_MINUTES = 0.5 # lower bound on speaking time to avoid inflated WPM on tiny sessions
