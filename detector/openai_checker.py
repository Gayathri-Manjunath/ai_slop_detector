"""
OpenAI-based secondary verification layer.
Uses the OpenAI API as a second opinion, asking the model to reason about
stylistic AI "tells" (genericness, filler transitions, lack of specificity)
rather than relying purely on a statistical classifier.
"""

import os
import json
from openai import OpenAI

SYSTEM_PROMPT = """You are an expert content analyst specializing in detecting AI-generated text.
Given a piece of text, decide whether it was most likely written by an AI language model
("ai-generated") or by a human ("human-written").

Look for signs such as:
- Generic, repetitive sentence structure
- Overly balanced or "safe" tone with no strong personal voice
- Filler transition phrases (e.g. "In today's world", "It is important to note")
- Lack of concrete, specific, personal detail
- Unnaturally even pacing with no tangents or mistakes

Respond ONLY with valid JSON in this exact format, no extra text:
{"label": "ai-generated" or "human-written", "reasoning": "1-2 sentence explanation"}
"""


def _get_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def verify_with_openai(text: str) -> dict:
    """
    Sends the text to the OpenAI API for a qualitative AI-authorship check.

    Returns:
        {"label": "ai-generated" | "human-written" | "unknown", "reasoning": str}
    """
    client = _get_client()
    if client is None:
        return {"label": "unknown", "reasoning": "OPENAI_API_KEY environment variable not set."}

    truncated_text = text[:3000]

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": truncated_text}
            ],
            temperature=0
        )

        raw_content = response.choices[0].message.content.strip()

        # Defensive parsing in case the model wraps JSON in code fences
        if raw_content.startswith("```"):
            raw_content = raw_content.strip("`")
            raw_content = raw_content.replace("json\n", "", 1)

        parsed = json.loads(raw_content)
        return {
            "label": parsed.get("label", "unknown"),
            "reasoning": parsed.get("reasoning", "")
        }

    except json.JSONDecodeError:
        return {"label": "unknown", "reasoning": "Could not parse OpenAI response."}
    except Exception as e:
        return {"label": "unknown", "reasoning": f"OpenAI check failed: {str(e)}"}
