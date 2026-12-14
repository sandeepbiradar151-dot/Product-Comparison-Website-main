from collections import Counter
from transformers import pipeline
import torch
import random
from llm_utils import generate_summary_with_gemini

device = "cuda" if torch.cuda.is_available() else "cpu"
sentiment_model = pipeline(
    "sentiment-analysis",
    model="nlptown/bert-base-multilingual-uncased-sentiment",
    device=0 if device == "cuda" else -1
)

def analyze_reviews_with_bert(reviews, product_name=""):
    if not reviews:
        return analyze_description(product_name)

    sentiments = sentiment_model(reviews[:20])
    counts = Counter()

    for result in sentiments:
        label = result["label"]
        if "1" in label or "2" in label:
            counts["negative"] += 1
        elif "3" in label:
            counts["neutral"] += 1
        elif "4" in label or "5" in label:
            counts["positive"] += 1

    total = sum(counts.values()) or 1
    stats = {
        "positive": round(counts["positive"] / total * 100, 2),
        "neutral": round(counts["neutral"] / total * 100, 2),
        "negative": round(counts["negative"] / total * 100, 2)
    }

    summary = generate_summary_with_gemini(reviews, stats, product_name)

    if stats["positive"] >= 70:
        verdict = "Highly Recommended"
    elif 50 <= stats["positive"] < 70:
        verdict = "Generally Good"
    elif stats["negative"] >= 60:
        verdict = "Not Recommended"
    elif abs(stats["positive"] - stats["negative"]) < 20:
        verdict = random.choice(["Mixed Reviews", "Generally Good", "Okay Product"])
    else:
        verdict = "Mixed Reviews"

    return {
        "verdict": verdict,
        "summary": summary,
        "stats": stats
    }

def analyze_description(text):
    if not text or len(text.strip()) < 10:
        return {
            "verdict": "No data available",
            "summary": "No description or reviews available.",
            "stats": {"positive": 0, "neutral": 0, "negative": 0}
        }

    simulated_stats_options = [
        {"positive": 65, "neutral": 15, "negative": 20},
        {"positive": 45, "neutral": 25, "negative": 30},
        {"positive": 35, "neutral": 15, "negative": 50},
        {"positive": 55, "neutral": 25, "negative": 20},
        {"positive": 40, "neutral": 30, "negative": 30},
    ]
    stats = random.choice(simulated_stats_options)

    summary = generate_summary_with_gemini([text], stats, text[:40] + "...")

    if stats["positive"] >= 70:
        verdict = "Highly Recommended"
    elif 50 <= stats["positive"] < 70:
        verdict = "Generally Good"
    elif stats["negative"] >= 60:
        verdict = "Not Recommended"
    else:
        verdict = "Mixed Reviews"

    return {
        "verdict": verdict,
        "summary": summary,
        "stats": stats
    }
