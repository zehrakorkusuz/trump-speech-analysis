"""Structured prompts for each analysis module."""

SYSTEM_PROMPT = """\
You are a political speech analyst with expertise in rhetoric, linguistics, and \
political communication. You analyze speeches objectively and rigorously, providing \
evidence-based assessments with direct quotes. Be precise with scores and measurements. \
Always respond with valid JSON matching the requested schema exactly."""


def rhetoric_prompt(title: str, date: str, context: str, transcript: str) -> str:
    return f"""\
Analyze the rhetorical and persuasion strategies in this speech.

**Speech:** {title}
**Date:** {date}
**Context:** {context}

**Transcript:**
{transcript}

Analyze and return a JSON object with these fields:
- "repetition_phrases": list of key repeated phrases/slogans used for emphasis
- "us_vs_them_score": float 0-1 (0=no us-vs-them framing, 1=extreme)
- "in_group_labels": terms used to define the in-group ("real Americans", "patriots", etc.)
- "out_group_labels": terms used for out-groups/enemies
- "rhetorical_devices": list of objects with "device" (name), "examples" (2-3 verbatim quotes), "frequency" (low/medium/high)
- "fear_hope_ratio": float ratio of fear appeals to hope appeals (>1 = more fear)
- "call_to_action": explicit calls to action
- "enemy_targets": list of objects with "target", "mentions" (count), "framing" (how attacked)
- "summary": 2-3 sentence summary of the rhetorical strategy

Return ONLY valid JSON, no markdown fences."""


def sentiment_prompt(title: str, date: str, context: str, transcript: str) -> str:
    return f"""\
Analyze the sentiment and emotional content of this speech.

**Speech:** {title}
**Date:** {date}
**Context:** {context}

**Transcript:**
{transcript}

Analyze and return a JSON object with these fields:
- "overall_sentiment": float -1 to +1 (-1=very negative, +1=very positive)
- "emotions": list of objects with "emotion" and "intensity" (0-1) for each of: anger, fear, pride, hope, contempt, joy, sadness
- "trajectory": list of 3 objects (opening/middle/closing) each with "segment", "sentiment" (-1 to 1), "dominant_emotion", "key_quote"
- "most_positive_quote": the most positive/uplifting verbatim quote
- "most_negative_quote": the most negative/dark verbatim quote
- "emotional_arc_summary": 2-3 sentence description of the emotional journey

Return ONLY valid JSON, no markdown fences."""


def topics_prompt(title: str, date: str, context: str, transcript: str) -> str:
    return f"""\
Analyze the topics and themes in this speech.

**Speech:** {title}
**Date:** {date}
**Context:** {context}

**Transcript:**
{transcript}

Analyze and return a JSON object with these fields:
- "primary_topics": list of 5-8 topic objects ordered by relevance, each with "topic" (name), "relevance" (0-1), "key_phrases" (2-3 representative phrases)
- "unique_topics": topics that are unusual or specific to THIS speech vs typical Trump speeches
- "topic_transitions": description of how the speaker moves between topics
- "summary": 2-3 sentence summary of the thematic content

Use these standard topic categories where applicable: Immigration, Economy/Jobs, Military/Defense, Media/Press, Political opponents, Law and order, Healthcare, Trade/Tariffs, Foreign policy, Election integrity, Infrastructure, Education, Energy, COVID/Pandemic, Personal grievances, American greatness/nationalism.

Return ONLY valid JSON, no markdown fences."""


def linguistics_prompt(title: str, date: str, context: str, transcript: str) -> str:
    return f"""\
Analyze the linguistic style of this speech.

**Speech:** {title}
**Date:** {date}
**Context:** {context}

**Transcript:**
{transcript}

Analyze and return a JSON object with these fields:
- "reading_level": estimated Flesch-Kincaid grade level (typically 4-8 for political speeches)
- "avg_sentence_length": average words per sentence
- "vocabulary_diversity": type-token ratio 0-1 (unique words / total words)
- "superlative_count": count of superlatives/intensifiers (tremendous, biggest, greatest, incredible, ever, most, worst, best, etc.)
- "superlative_examples": top examples of superlative usage (verbatim quotes)
- "pronoun_usage": object with "i_me_my" (% first-person singular), "we_us_our" (% first-person plural), "they_them_their" (% third-person) — should roughly sum to 100
- "filler_phrases": characteristic filler/discourse markers (believe me, frankly, by the way, etc.)
- "signature_words": 5-10 most characteristic/frequently used words
- "style_summary": 2-3 sentence summary of linguistic style

Return ONLY valid JSON, no markdown fences."""


PROMPTS = {
    "rhetoric": rhetoric_prompt,
    "sentiment": sentiment_prompt,
    "topics": topics_prompt,
    "linguistics": linguistics_prompt,
}
