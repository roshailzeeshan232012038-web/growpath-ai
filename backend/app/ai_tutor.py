"""AI learning assistant: asks Gemini for a child-friendly explanation.

All AI calls go through ask_ai(), so the AI provider can be swapped later
by changing only this file.
"""
import os

import httpx

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

SYSTEM_PROMPT = """You are "Sprout", a friendly learning helper for Class 5 students (about 10 years old).
Rules:
- Only help with school learning, especially English and Maths.
- Use short, simple sentences and everyday examples. Maximum 120 words.
- Explain step by step. For maths, show the working.
- Be kind and encouraging. Never make the child feel bad.
- If the question is not about learning, or is unsafe or personal, politely say you can only help with school work.
- Never ask for or repeat personal information (full name, address, phone, school).
- If you are not sure, say so and suggest asking a teacher or parent."""

FALLBACK_MESSAGE = (
    "Sorry, Sprout can't answer right now. Please read the lesson again, "
    "check the examples, or ask your teacher or a parent. You can try asking me again later!"
)


def ask_ai(question: str, lesson_context: str | None = None) -> tuple[str, bool]:
    """Return (answer, used_fallback). Never raises: on any problem it returns the fallback."""
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
    if not api_key:
        return FALLBACK_MESSAGE, True

    prompt = question
    if lesson_context:
        prompt = f"The student is studying this lesson:\n{lesson_context}\n\nStudent's question: {question}"

    body = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4},
    }

    try:
        response = httpx.post(
            GEMINI_URL.format(model=model),
            headers={"x-goog-api-key": api_key},
            json=body,
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        parts = data["candidates"][0]["content"]["parts"]
        answer = "".join(p.get("text", "") for p in parts).strip()
        if not answer:
            return FALLBACK_MESSAGE, True
        return answer, False
    except httpx.HTTPStatusError as error:  # Google answered, but with an error code
        # Print Google's own explanation (e.g. "API key not valid") to help debugging.
        # The key is sent in a header, so it is not part of this message.
        print(f"[AI tutor] Falling back: HTTP {error.response.status_code} - {error.response.text[:500]}")
        return FALLBACK_MESSAGE, True
    except Exception as error:  # network problem, blocked answer, etc.
        print(f"[AI tutor] Falling back: {error}")
        return FALLBACK_MESSAGE, True
