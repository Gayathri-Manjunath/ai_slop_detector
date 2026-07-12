"""
Hugging Face-based AI text detector.
Uses a pretrained transformer classifier (RoBERTa fine-tuned to detect
GPT-style generated text) to estimate the probability that a piece of
text was AI-generated.
"""

from transformers import pipeline

MODEL_NAME = "openai-community/roberta-base-openai-detector"

_detector = None


def _get_detector():
    """Lazily loads the Hugging Face pipeline (downloaded once, cached after)."""
    global _detector
    if _detector is None:
        _detector = pipeline(
            "text-classification",
            model=MODEL_NAME,
            truncation=True
        )
    return _detector


def detect_with_huggingface(text: str) -> dict:
    """
    Runs the text through the Hugging Face model and returns a
    normalized AI-probability score.

    Returns:
        {
            "label": "Fake" | "Real",
            "confidence": float (0-1, model's confidence in its label),
            "ai_probability": float (0-1, probability text is AI-generated)
        }
    """
    detector = _get_detector()

    # Model has a token limit; keep input at a safe character length
    truncated_text = text[:2000]
    result = detector(truncated_text)[0]

    label = result["label"]        # "Fake" == AI-generated, "Real" == human-written
    score = result["score"]

    ai_probability = score if label == "Fake" else (1 - score)

    return {
        "label": label,
        "confidence": round(score, 3),
        "ai_probability": round(ai_probability, 3)
    }
