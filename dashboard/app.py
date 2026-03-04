"""Streamlit dashboard for Trump speech analysis results."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
SPEECHES_DIR = Path(__file__).resolve().parent.parent / "data" / "speeches"

st.set_page_config(page_title="Trump Speech Analysis", layout="wide")


# ── Data Loading ─────────────────────────────────────────────────────────────


@st.cache_data
def load_results() -> list[dict]:
    results = []
    for fp in sorted(RESULTS_DIR.glob("*.json")):
        results.append(json.loads(fp.read_text()))
    return results


@st.cache_data
def load_speeches() -> dict[str, dict]:
    speeches = {}
    for fp in sorted(SPEECHES_DIR.glob("*.json")):
        data = json.loads(fp.read_text())
        speeches[data["id"]] = data
    return speeches


def build_overview_df(results: list[dict], speeches: dict[str, dict]) -> pd.DataFrame:
    rows = []
    for r in results:
        sid = r["speech_id"]
        meta = speeches.get(sid, {})
        rows.append(
            {
                "Speech": meta.get("title", sid),
                "Date": meta.get("date", ""),
                "Words": len(meta.get("transcript", "").split()),
                "Sentiment": r["sentiment"]["overall_sentiment"],
                "Us vs Them": r["rhetoric"]["us_vs_them_score"],
                "Fear/Hope Ratio": r["rhetoric"]["fear_hope_ratio"],
                "Reading Level": r["linguistics"]["reading_level"],
                "Avg Sentence Len": r["linguistics"]["avg_sentence_length"],
                "Vocab Diversity": r["linguistics"]["vocabulary_diversity"],
                "Superlatives": r["linguistics"]["superlative_count"],
                "speech_id": sid,
            }
        )
    return pd.DataFrame(rows)


# ── Sidebar ──────────────────────────────────────────────────────────────────


results = load_results()
speeches = load_speeches()

if not results:
    st.error("No analysis results found. Run `python -m analysis.analyze` first.")
    st.stop()

overview_df = build_overview_df(results, speeches)

st.sidebar.title("Trump Speech Analysis")
page = st.sidebar.radio(
    "Navigate",
    ["Overview", "Sentiment & Emotion", "Rhetoric & Persuasion", "Topics", "Linguistics", "Speech Detail"],
)


# ── Page: Overview ───────────────────────────────────────────────────────────


def page_overview():
    st.title("Overview — 20 Speeches at a Glance")

    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Speeches Analyzed", len(results))
    col2.metric("Total Words", f"{overview_df['Words'].sum():,}")
    avg_sent = overview_df["Sentiment"].mean()
    col3.metric("Avg Sentiment", f"{avg_sent:+.2f}")
    col4.metric("Avg Reading Level", f"Grade {overview_df['Reading Level'].mean():.1f}")

    st.markdown("---")

    # Sentiment over time
    fig = px.bar(
        overview_df,
        x="Date",
        y="Sentiment",
        color="Sentiment",
        color_continuous_scale="RdYlGn",
        hover_name="Speech",
        title="Overall Sentiment by Speech (chronological)",
    )
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

    # Summary table
    st.subheader("All Speeches")
    display_cols = [c for c in overview_df.columns if c != "speech_id"]
    st.dataframe(
        overview_df[display_cols].style.format(
            {
                "Sentiment": "{:+.2f}",
                "Us vs Them": "{:.2f}",
                "Fear/Hope Ratio": "{:.2f}",
                "Reading Level": "{:.1f}",
                "Avg Sentence Len": "{:.1f}",
                "Vocab Diversity": "{:.3f}",
            }
        ),
        use_container_width=True,
        height=600,
    )


# ── Page: Sentiment & Emotion ───────────────────────────────────────────────


def page_sentiment():
    st.title("Sentiment & Emotion Analysis")

    # Emotion heatmap
    emotion_data = []
    for r in results:
        sid = r["speech_id"]
        title = speeches.get(sid, {}).get("title", sid)
        for emo in r["sentiment"]["emotions"]:
            emotion_data.append(
                {"Speech": title, "Emotion": emo["emotion"].capitalize(), "Intensity": emo["intensity"]}
            )
    emo_df = pd.DataFrame(emotion_data)
    pivot = emo_df.pivot(index="Speech", columns="Emotion", values="Intensity")
    # Order by speech date
    speech_order = [speeches.get(r["speech_id"], {}).get("title", r["speech_id"]) for r in results]
    pivot = pivot.reindex(speech_order)

    fig = px.imshow(
        pivot,
        color_continuous_scale="YlOrRd",
        title="Emotion Intensity Heatmap",
        aspect="auto",
    )
    fig.update_layout(height=600)
    st.plotly_chart(fig, use_container_width=True)

    # Sentiment trajectory comparison
    st.subheader("Sentiment Trajectory (Opening → Middle → Closing)")
    traj_data = []
    for r in results:
        sid = r["speech_id"]
        title = speeches.get(sid, {}).get("title", sid)
        for seg in r["sentiment"]["trajectory"]:
            traj_data.append(
                {"Speech": title, "Segment": seg["segment"].capitalize(), "Sentiment": seg["sentiment"]}
            )
    traj_df = pd.DataFrame(traj_data)
    fig2 = px.line(
        traj_df,
        x="Segment",
        y="Sentiment",
        color="Speech",
        markers=True,
        title="Sentiment Arc Within Each Speech",
        category_orders={"Segment": ["Opening", "Middle", "Closing"]},
    )
    fig2.update_layout(height=500)
    st.plotly_chart(fig2, use_container_width=True)

    # Notable quotes
    st.subheader("Most Positive & Negative Quotes")
    for r in results:
        sid = r["speech_id"]
        title = speeches.get(sid, {}).get("title", sid)
        with st.expander(title):
            st.markdown(f'**Most Positive:** "{r["sentiment"]["most_positive_quote"]}"')
            st.markdown(f'**Most Negative:** "{r["sentiment"]["most_negative_quote"]}"')
            st.markdown(f"**Arc:** {r['sentiment']['emotional_arc_summary']}")


# ── Page: Rhetoric & Persuasion ─────────────────────────────────────────────


def page_rhetoric():
    st.title("Rhetoric & Persuasion Analysis")

    # Us vs Them score over time
    fig = px.bar(
        overview_df,
        x="Date",
        y="Us vs Them",
        hover_name="Speech",
        color="Us vs Them",
        color_continuous_scale="Reds",
        title="Us-vs-Them Framing Intensity Over Time",
    )
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

    # Fear/Hope ratio
    fig2 = px.bar(
        overview_df,
        x="Date",
        y="Fear/Hope Ratio",
        hover_name="Speech",
        color="Fear/Hope Ratio",
        color_continuous_scale="RdYlGn_r",
        title="Fear-to-Hope Appeal Ratio (>1 = more fear, <1 = more hope)",
    )
    fig2.add_hline(y=1.0, line_dash="dash", line_color="gray", annotation_text="Balanced")
    fig2.update_layout(height=400)
    st.plotly_chart(fig2, use_container_width=True)

    # Enemy targets aggregated
    st.subheader("Enemy Targets Across All Speeches")
    target_counts: dict[str, int] = {}
    for r in results:
        for t in r["rhetoric"]["enemy_targets"]:
            name = t["target"]
            target_counts[name] = target_counts.get(name, 0) + t["mentions"]
    target_df = pd.DataFrame(
        sorted(target_counts.items(), key=lambda x: -x[1]), columns=["Target", "Total Mentions"]
    )
    if not target_df.empty:
        fig3 = px.bar(
            target_df.head(20),
            x="Total Mentions",
            y="Target",
            orientation="h",
            title="Top 20 Named Enemy Targets",
        )
        fig3.update_layout(height=500, yaxis={"autorange": "reversed"})
        st.plotly_chart(fig3, use_container_width=True)

    # Rhetorical devices per speech
    st.subheader("Rhetorical Devices Detail")
    for r in results:
        sid = r["speech_id"]
        title = speeches.get(sid, {}).get("title", sid)
        with st.expander(title):
            st.markdown(f"**Strategy:** {r['rhetoric']['summary']}")
            st.markdown(f"**Repeated Phrases:** {', '.join(r['rhetoric']['repetition_phrases'])}")
            st.markdown(f"**In-group:** {', '.join(r['rhetoric']['in_group_labels'])}")
            st.markdown(f"**Out-group:** {', '.join(r['rhetoric']['out_group_labels'])}")
            for dev in r["rhetoric"]["rhetorical_devices"]:
                st.markdown(f"- **{dev['device']}** ({dev['frequency']}): {'; '.join(dev['examples'][:2])}")


# ── Page: Topics ─────────────────────────────────────────────────────────────


def page_topics():
    st.title("Topic Analysis")

    # Topic heatmap across speeches
    topic_data = []
    for r in results:
        sid = r["speech_id"]
        title = speeches.get(sid, {}).get("title", sid)
        for t in r["topics"]["primary_topics"]:
            topic_data.append({"Speech": title, "Topic": t["topic"], "Relevance": t["relevance"]})
    topic_df = pd.DataFrame(topic_data)
    if not topic_df.empty:
        pivot = topic_df.pivot_table(index="Speech", columns="Topic", values="Relevance", fill_value=0)
        speech_order = [speeches.get(r["speech_id"], {}).get("title", r["speech_id"]) for r in results]
        pivot = pivot.reindex(speech_order)

        fig = px.imshow(
            pivot,
            color_continuous_scale="Blues",
            title="Topic Relevance Heatmap Across Speeches",
            aspect="auto",
        )
        fig.update_layout(height=700)
        st.plotly_chart(fig, use_container_width=True)

    # Topic prevalence aggregated
    st.subheader("Most Common Topics (Aggregated)")
    agg: dict[str, float] = {}
    for r in results:
        for t in r["topics"]["primary_topics"]:
            agg[t["topic"]] = agg.get(t["topic"], 0) + t["relevance"]
    agg_df = pd.DataFrame(sorted(agg.items(), key=lambda x: -x[1]), columns=["Topic", "Cumulative Relevance"])
    if not agg_df.empty:
        fig2 = px.bar(agg_df.head(15), x="Cumulative Relevance", y="Topic", orientation="h")
        fig2.update_layout(height=500, yaxis={"autorange": "reversed"})
        st.plotly_chart(fig2, use_container_width=True)

    # Unique topics per speech
    st.subheader("Unique/Unusual Topics Per Speech")
    for r in results:
        sid = r["speech_id"]
        title = speeches.get(sid, {}).get("title", sid)
        unique = r["topics"].get("unique_topics", [])
        if unique:
            with st.expander(title):
                for u in unique:
                    st.markdown(f"- {u}")
                st.markdown(f"**Summary:** {r['topics']['summary']}")


# ── Page: Linguistics ───────────────────────────────────────────────────────


def page_linguistics():
    st.title("Linguistic Style Analysis")

    col1, col2 = st.columns(2)

    with col1:
        fig = px.line(
            overview_df,
            x="Date",
            y="Reading Level",
            markers=True,
            hover_name="Speech",
            title="Flesch-Kincaid Reading Level Over Time",
        )
        fig.update_layout(height=350)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.line(
            overview_df,
            x="Date",
            y="Vocab Diversity",
            markers=True,
            hover_name="Speech",
            title="Vocabulary Diversity (Type-Token Ratio)",
        )
        fig2.update_layout(height=350)
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        fig3 = px.bar(
            overview_df,
            x="Date",
            y="Superlatives",
            hover_name="Speech",
            color="Superlatives",
            color_continuous_scale="Oranges",
            title="Superlative/Intensifier Count Per Speech",
        )
        fig3.update_layout(height=350)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        fig4 = px.bar(
            overview_df,
            x="Date",
            y="Avg Sentence Len",
            hover_name="Speech",
            title="Average Sentence Length (words)",
        )
        fig4.update_layout(height=350)
        st.plotly_chart(fig4, use_container_width=True)

    # Pronoun usage stacked bar
    st.subheader("Pronoun Usage Breakdown")
    pronoun_data = []
    for r in results:
        sid = r["speech_id"]
        title = speeches.get(sid, {}).get("title", sid)
        p = r["linguistics"]["pronoun_usage"]
        pronoun_data.append({"Speech": title, "I/Me/My": p["i_me_my"], "We/Us/Our": p["we_us_our"], "They/Them/Their": p["they_them_their"]})
    pronoun_df = pd.DataFrame(pronoun_data)
    speech_order = [speeches.get(r["speech_id"], {}).get("title", r["speech_id"]) for r in results]
    pronoun_df["Speech"] = pd.Categorical(pronoun_df["Speech"], categories=speech_order, ordered=True)
    pronoun_df = pronoun_df.sort_values("Speech")

    fig5 = go.Figure()
    for col, color in [("I/Me/My", "#ef553b"), ("We/Us/Our", "#636efa"), ("They/Them/Their", "#00cc96")]:
        fig5.add_trace(go.Bar(name=col, x=pronoun_df["Speech"], y=pronoun_df[col]))
    fig5.update_layout(barmode="stack", title="Pronoun Distribution", height=450, xaxis_tickangle=-45)
    st.plotly_chart(fig5, use_container_width=True)

    # Signature words
    st.subheader("Signature Words & Filler Phrases")
    for r in results:
        sid = r["speech_id"]
        title = speeches.get(sid, {}).get("title", sid)
        with st.expander(title):
            st.markdown(f"**Signature words:** {', '.join(r['linguistics']['signature_words'])}")
            st.markdown(f"**Filler phrases:** {', '.join(r['linguistics']['filler_phrases'])}")
            st.markdown(f"**Style:** {r['linguistics']['style_summary']}")


# ── Page: Speech Detail ─────────────────────────────────────────────────────


def page_detail():
    st.title("Speech Detail View")

    speech_options = {
        speeches.get(r["speech_id"], {}).get("title", r["speech_id"]): r["speech_id"]
        for r in results
    }
    selected_title = st.selectbox("Select a speech", list(speech_options.keys()))
    selected_id = speech_options[selected_title]

    result = next(r for r in results if r["speech_id"] == selected_id)
    meta = speeches.get(selected_id, {})

    st.markdown(f"**Date:** {meta.get('date', 'N/A')} | **Location:** {meta.get('location', 'N/A')}")
    st.markdown(f"**Context:** {meta.get('context', '')}")
    st.markdown(f"**Word count:** {len(meta.get('transcript', '').split()):,}")

    st.markdown("---")

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        ["Rhetoric", "Sentiment", "Topics", "Linguistics", "Full Transcript"]
    )

    with tab1:
        rh = result["rhetoric"]
        st.markdown(f"### Rhetorical Strategy\n{rh['summary']}")
        col1, col2, col3 = st.columns(3)
        col1.metric("Us vs Them Score", f"{rh['us_vs_them_score']:.2f}")
        col2.metric("Fear/Hope Ratio", f"{rh['fear_hope_ratio']:.2f}")
        col3.metric("Enemy Targets", len(rh["enemy_targets"]))

        st.markdown(f"**Repeated phrases:** {', '.join(rh['repetition_phrases'])}")
        st.markdown(f"**In-group:** {', '.join(rh['in_group_labels'])}")
        st.markdown(f"**Out-group:** {', '.join(rh['out_group_labels'])}")
        st.markdown(f"**Calls to action:** {', '.join(rh['call_to_action'])}")

        if rh["enemy_targets"]:
            st.markdown("**Enemy targets:**")
            for et in rh["enemy_targets"]:
                st.markdown(f"- **{et['target']}** ({et['mentions']}x): {et['framing']}")

    with tab2:
        se = result["sentiment"]
        col1, col2 = st.columns(2)
        col1.metric("Overall Sentiment", f"{se['overall_sentiment']:+.2f}")
        col2.markdown(f"**Arc:** {se['emotional_arc_summary']}")

        # Emotion radar
        emotions = se["emotions"]
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(
            r=[e["intensity"] for e in emotions],
            theta=[e["emotion"].capitalize() for e in emotions],
            fill="toself",
            name="Emotions",
        ))
        fig.update_layout(polar=dict(radialaxis=dict(range=[0, 1])), height=400, title="Emotion Profile")
        st.plotly_chart(fig, use_container_width=True)

        st.markdown(f'**Most positive:** "{se["most_positive_quote"]}"')
        st.markdown(f'**Most negative:** "{se["most_negative_quote"]}"')

    with tab3:
        tp = result["topics"]
        st.markdown(f"### Topic Summary\n{tp['summary']}")
        for t in tp["primary_topics"]:
            st.markdown(f"- **{t['topic']}** (relevance: {t['relevance']:.2f}): {', '.join(t['key_phrases'])}")
        if tp["unique_topics"]:
            st.markdown(f"**Unique topics:** {', '.join(tp['unique_topics'])}")

    with tab4:
        li = result["linguistics"]
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Reading Level", f"Grade {li['reading_level']:.1f}")
        col2.metric("Avg Sentence", f"{li['avg_sentence_length']:.1f} words")
        col3.metric("Vocab Diversity", f"{li['vocabulary_diversity']:.3f}")
        col4.metric("Superlatives", li["superlative_count"])

        st.markdown(f"**Style:** {li['style_summary']}")
        st.markdown(f"**Signature words:** {', '.join(li['signature_words'])}")
        st.markdown(f"**Filler phrases:** {', '.join(li['filler_phrases'])}")
        st.markdown(f"**Top superlatives:** {', '.join(li['superlative_examples'][:5])}")

        p = li["pronoun_usage"]
        st.markdown(f"**Pronouns:** I/Me/My: {p['i_me_my']:.0f}% | We/Us/Our: {p['we_us_our']:.0f}% | They/Them: {p['they_them_their']:.0f}%")

    with tab5:
        transcript = meta.get("transcript", "No transcript available")
        st.text_area("Full Transcript", transcript, height=500)


# ── Router ───────────────────────────────────────────────────────────────────

PAGES = {
    "Overview": page_overview,
    "Sentiment & Emotion": page_sentiment,
    "Rhetoric & Persuasion": page_rhetoric,
    "Topics": page_topics,
    "Linguistics": page_linguistics,
    "Speech Detail": page_detail,
}

PAGES[page]()
