"""Main analysis pipeline — calls Claude Sonnet for each speech × module."""

from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from analysis.models import (
    LinguisticAnalysis,
    RhetoricAnalysis,
    SentimentAnalysis,
    SpeechAnalysisResult,
    SpeechMeta,
    TopicAnalysis,
)
from analysis.prompts import PROMPTS, SYSTEM_PROMPT

load_dotenv()

SPEECHES_DIR = Path(__file__).resolve().parent.parent / "data" / "speeches"
RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
MODEL = "claude-sonnet-4-5-20250929"
MAX_CONCURRENT = 5  # rate-limit friendly

VALIDATORS = {
    "rhetoric": RhetoricAnalysis,
    "sentiment": SentimentAnalysis,
    "topics": TopicAnalysis,
    "linguistics": LinguisticAnalysis,
}


def load_speeches() -> list[SpeechMeta]:
    """Load all speech JSON files from data/speeches/."""
    speeches = []
    for fp in sorted(SPEECHES_DIR.glob("*.json")):
        data = json.loads(fp.read_text())
        meta = SpeechMeta(**data)
        meta.word_count = len(meta.transcript.split())
        speeches.append(meta)
    return speeches


async def analyze_module(
    client: anthropic.AsyncAnthropic,
    speech: SpeechMeta,
    module: str,
    semaphore: asyncio.Semaphore,
) -> dict:
    """Run one analysis module on one speech."""
    prompt_fn = PROMPTS[module]
    user_prompt = prompt_fn(speech.title, speech.date, speech.context, speech.transcript)

    async with semaphore:
        print(f"  ⏳ {speech.id} / {module}...")
        response = await client.messages.create(
            model=MODEL,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )

    raw = response.content[0].text
    # Strip markdown fences if the model included them anyway
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]

    parsed = json.loads(raw)
    # Validate through Pydantic
    validated = VALIDATORS[module](**parsed)
    print(f"  ✅ {speech.id} / {module}")
    return validated.model_dump()


async def analyze_speech(
    client: anthropic.AsyncAnthropic,
    speech: SpeechMeta,
    semaphore: asyncio.Semaphore,
    force: bool = False,
) -> SpeechAnalysisResult:
    """Run all 4 modules on a single speech, with caching."""
    result_path = RESULTS_DIR / f"{speech.id}.json"
    if result_path.exists() and not force:
        print(f"⏭️  {speech.id} (cached)")
        data = json.loads(result_path.read_text())
        return SpeechAnalysisResult(**data)

    print(f"🔍 Analyzing: {speech.title} ({speech.date})")

    tasks = {
        module: analyze_module(client, speech, module, semaphore)
        for module in PROMPTS
    }
    results = {}
    for module, coro in tasks.items():
        results[module] = await coro

    result = SpeechAnalysisResult(
        speech_id=speech.id,
        rhetoric=RhetoricAnalysis(**results["rhetoric"]),
        sentiment=SentimentAnalysis(**results["sentiment"]),
        topics=TopicAnalysis(**results["topics"]),
        linguistics=LinguisticAnalysis(**results["linguistics"]),
    )

    RESULTS_DIR.mkdir(exist_ok=True)
    result_path.write_text(result.model_dump_json(indent=2))
    return result


async def run_all(force: bool = False) -> list[SpeechAnalysisResult]:
    """Analyze all speeches."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("❌ Set ANTHROPIC_API_KEY in .env")
        sys.exit(1)

    client = anthropic.AsyncAnthropic(api_key=api_key)
    semaphore = asyncio.Semaphore(MAX_CONCURRENT)
    speeches = load_speeches()

    print(f"Found {len(speeches)} speeches\n")

    results = []
    for speech in speeches:
        result = await analyze_speech(client, speech, semaphore, force=force)
        results.append(result)

    print(f"\n✅ Done — {len(results)} speeches analyzed")
    print(f"Results saved to {RESULTS_DIR}/")
    return results


def main():
    force = "--force" in sys.argv
    asyncio.run(run_all(force=force))


if __name__ == "__main__":
    main()
