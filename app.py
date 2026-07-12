"""
AI Slop Detector
----------------
A Flask web app that analyzes text (or scrapes text from a URL) and predicts
whether it was likely written by AI ("slop") or a human, using a Hugging Face
transformer model combined with a secondary OpenAI-based check.
"""

from flask import Flask, render_template, request, jsonify

from scraper.web_scraper import scrape_text_from_url
from detector.hf_detector import detect_with_huggingface
from detector.openai_checker import verify_with_openai

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True) or {}
    input_type = data.get("type", "text")
    content = (data.get("content") or "").strip()

    if not content:
        return jsonify({"error": "No input provided."}), 400

    if input_type == "url":
        try:
            text = scrape_text_from_url(content)
        except Exception as e:
            return jsonify({"error": f"Failed to scrape URL: {str(e)}"}), 400
    else:
        text = content

    word_count = len(text.split())
    if word_count < 20:
        return jsonify({
            "error": f"Not enough text to analyze (found {word_count} words, need at least 20)."
        }), 400

    hf_result = detect_with_huggingface(text)
    openai_result = verify_with_openai(text)
    verdict = combine_results(hf_result, openai_result)

    return jsonify({
        "word_count": word_count,
        "huggingface_result": hf_result,
        "openai_result": openai_result,
        "final_verdict": verdict
    })


def combine_results(hf_result: dict, openai_result: dict) -> dict:
    """
    Combines the Hugging Face probability score with the OpenAI qualitative
    label into a single, human-readable verdict.
    """
    ai_probability = hf_result.get("ai_probability", 0.0)
    openai_label = openai_result.get("label", "unknown")

    if ai_probability >= 0.75 or openai_label == "ai-generated":
        tag = "AI-Generated (Slop)"
        emoji = "🔴"
    elif ai_probability >= 0.45:
        tag = "Possibly AI-Assisted"
        emoji = "🟡"
    else:
        tag = "Likely Human-Written"
        emoji = "🟢"

    return {
        "tag": tag,
        "emoji": emoji,
        "confidence": round(ai_probability * 100, 1)
    }


if __name__ == "__main__":
    app.run(debug=True)
