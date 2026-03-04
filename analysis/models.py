"""Pydantic models for structured LLM analysis output."""

from __future__ import annotations

from pydantic import BaseModel, Field


# ── Speech metadata ──────────────────────────────────────────────────────────


class SpeechMeta(BaseModel):
    id: str
    title: str
    date: str
    location: str
    context: str
    word_count: int = 0
    transcript: str = ""


# ── Module 1: Rhetoric & Persuasion ─────────────────────────────────────────


class RhetoricalDevice(BaseModel):
    device: str = Field(description="Name of the rhetorical device")
    examples: list[str] = Field(description="2-3 verbatim quotes illustrating this device")
    frequency: str = Field(description="low / medium / high")


class EnemyTarget(BaseModel):
    target: str
    mentions: int
    framing: str = Field(description="How the target is framed/attacked")


class RhetoricAnalysis(BaseModel):
    repetition_phrases: list[str] = Field(
        description="Key repeated phrases/slogans used for emphasis"
    )
    us_vs_them_score: float = Field(
        ge=0, le=1, description="0=no us-vs-them framing, 1=extreme"
    )
    in_group_labels: list[str] = Field(description="Terms used for in-group identity")
    out_group_labels: list[str] = Field(description="Terms used for out-groups/enemies")
    rhetorical_devices: list[RhetoricalDevice]
    fear_hope_ratio: float = Field(
        description="Ratio of fear appeals to hope appeals. >1 means more fear, <1 means more hope"
    )
    call_to_action: list[str] = Field(description="Explicit calls to action in the speech")
    enemy_targets: list[EnemyTarget]
    summary: str = Field(description="2-3 sentence summary of rhetorical strategy")


# ── Module 2: Sentiment & Emotion ───────────────────────────────────────────


class EmotionScore(BaseModel):
    emotion: str
    intensity: float = Field(ge=0, le=1)


class SentimentSegment(BaseModel):
    segment: str = Field(description="opening / middle / closing")
    sentiment: float = Field(ge=-1, le=1, description="-1=very negative, +1=very positive")
    dominant_emotion: str
    key_quote: str


class SentimentAnalysis(BaseModel):
    overall_sentiment: float = Field(ge=-1, le=1)
    emotions: list[EmotionScore] = Field(
        description="Scores for: anger, fear, pride, hope, contempt, joy, sadness"
    )
    trajectory: list[SentimentSegment] = Field(
        description="Sentiment at opening, middle, and closing of speech"
    )
    most_positive_quote: str
    most_negative_quote: str
    emotional_arc_summary: str = Field(description="2-3 sentence description of emotional journey")


# ── Module 3: Topic Modeling ────────────────────────────────────────────────


class TopicScore(BaseModel):
    topic: str
    relevance: float = Field(ge=0, le=1, description="How prominent this topic is in the speech")
    key_phrases: list[str] = Field(description="2-3 representative phrases for this topic")


class TopicAnalysis(BaseModel):
    primary_topics: list[TopicScore] = Field(
        description="Top 5-8 topics, ordered by relevance"
    )
    unique_topics: list[str] = Field(
        description="Topics that are unusual or specific to this speech vs typical Trump speeches"
    )
    topic_transitions: str = Field(
        description="How the speaker moves between topics throughout the speech"
    )
    summary: str


# ── Module 4: Linguistic Style ──────────────────────────────────────────────


class PronounUsage(BaseModel):
    i_me_my: float = Field(description="Percentage of pronouns that are first-person singular")
    we_us_our: float = Field(description="Percentage that are first-person plural")
    they_them_their: float = Field(description="Percentage that are third-person")


class LinguisticAnalysis(BaseModel):
    reading_level: float = Field(description="Flesch-Kincaid grade level estimate")
    avg_sentence_length: float = Field(description="Average words per sentence")
    vocabulary_diversity: float = Field(
        ge=0, le=1, description="Type-token ratio (unique words / total words)"
    )
    superlative_count: int = Field(
        description="Count of superlatives/intensifiers (tremendous, biggest, greatest, ever, etc.)"
    )
    superlative_examples: list[str] = Field(description="Top examples of superlative usage")
    pronoun_usage: PronounUsage
    filler_phrases: list[str] = Field(
        description="Characteristic filler/discourse markers (believe me, frankly, etc.)"
    )
    signature_words: list[str] = Field(
        description="5-10 most characteristic/frequently used words in this speech"
    )
    style_summary: str = Field(description="2-3 sentence summary of linguistic style")


# ── Combined result ─────────────────────────────────────────────────────────


class SpeechAnalysisResult(BaseModel):
    speech_id: str
    rhetoric: RhetoricAnalysis
    sentiment: SentimentAnalysis
    topics: TopicAnalysis
    linguistics: LinguisticAnalysis
