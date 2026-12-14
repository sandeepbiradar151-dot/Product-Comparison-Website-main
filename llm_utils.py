import os
from google import genai


# Gemini API configuration
API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

MODEL_NAME = "gemini-3.8-flash"


def generate_summary_with_gemini(reviews, stats, product_name=""):

    if not API_KEY:
        print("ERROR: Gemini API key is missing.")
        return "Gemini API key not configured."

    if not reviews:
        return "No customer reviews available for summary."

    # Initialize Gemini client
    client = genai.Client(api_key=API_KEY)

    # Limit reviews to 10
    trimmed_reviews = reviews[:10]

    formatted_reviews = "\n".join(
        [f"- {review}" for review in trimmed_reviews]
    )

    prompt = f"""
You are a helpful shopping assistant.

Analyze customer reviews for this product.

Product: {product_name}

Sentiment Statistics:
- Positive: {stats.get('positive', 0)}%
- Neutral: {stats.get('neutral', 0)}%
- Negative: {stats.get('negative', 0)}%

Customer Reviews:
{formatted_reviews}

Provide:
1. Overall customer sentiment.
2. Product quality impression.
3. Final verdict using one of these:
   Highly Recommended
   Generally Good
   Mixed Reviews
   Not Recommended

Keep the response within 4 sentences.
Be specific to this product.
Do not invent product features or customer experiences.
"""

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        if response.text:
            return response.text.strip()

        return "Gemini returned an empty response."

    except Exception as e:
        print(f"Gemini summary generation failed: {e}")
        return "Summary could not be generated. Please check the Gemini API configuration."