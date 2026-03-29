import base64
import time

from google import genai
from google.genai import types

_client = None


def initialize_client(api_key):
    """Configure the Gemini client with the provided API key."""
    global _client
    _client = genai.Client(api_key=api_key)


def build_prompt_from_history(chat_history):
    """
    Build a single prompt string from the full chat history.
    Only user messages are used as placement instructions.
    """
    user_instructions = [
        msg["content"]
        for msg in chat_history
        if msg["role"] == "user"
    ]

    if not user_instructions:
        return (
            "Insert the person from the second image into the base photo "
            "from the first image naturally."
        )

    numbered = "\n".join(
        f'{i + 1}. "{instr}"' for i, instr in enumerate(user_instructions)
    )

    return (
        "You are compositing a person into a photograph.\n\n"
        "Conversation history of placement instructions:\n"
        f"{numbered}\n\n"
        "Apply all instructions cumulatively. The latest instruction refines "
        "the previous result.\n"
        "Insert the person from the second image into the base photo from the "
        "first image. Make the composite look realistic and natural — match "
        "lighting, shadows, facial expresssion and perspective."
    )


def compose_image(base_image_b64, person_image_b64, model_id, chat_history):
    """
    Call the Gemini API to composite the person into the base photo.

    Returns:
        {
            "image": base64_str | None,
            "generation_time": float,
            "model_used": str,
            "status": "success" | "error",
            "error_message": str | None
        }
    """
    prompt = build_prompt_from_history(chat_history)

    base_bytes = base64.b64decode(base_image_b64)
    person_bytes = base64.b64decode(person_image_b64)

    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part(text=prompt),
                types.Part(
                    inline_data=types.Blob(mime_type="image/jpeg", data=base_bytes)
                ),
                types.Part(
                    inline_data=types.Blob(mime_type="image/jpeg", data=person_bytes)
                ),
            ],
        )
    ]

    config = types.GenerateContentConfig(
        response_modalities=["IMAGE", "TEXT"]
    )

    start = time.time()
    try:
        response = _client.models.generate_content(
            model=model_id,
            contents=contents,
            config=config,
        )
        elapsed = round(time.time() - start, 2)

        result_image_b64 = None
        for part in response.candidates[0].content.parts:
            if part.inline_data is not None:
                result_image_b64 = base64.b64encode(part.inline_data.data).decode("utf-8")
                break

        if result_image_b64 is None:
            return {
                "image": None,
                "generation_time": elapsed,
                "model_used": model_id,
                "status": "error",
                "error_message": "No image returned in API response.",
                "tokens": None,
            }

        usage = response.usage_metadata
        tokens = {
            "prompt": getattr(usage, "prompt_token_count", 0),
            "output": getattr(usage, "candidates_token_count", 0),
            "total": getattr(usage, "total_token_count", 0),
        } if usage else None

        return {
            "image": result_image_b64,
            "generation_time": elapsed,
            "model_used": model_id,
            "status": "success",
            "error_message": None,
            "tokens": tokens,
        }

    except Exception as e:
        elapsed = round(time.time() - start, 2)
        return {
            "image": None,
            "generation_time": elapsed,
            "model_used": model_id,
            "status": "error",
            "error_message": handle_api_error(e),
        }


def handle_api_error(error):
    """Return a user-friendly error message for common API errors."""
    msg = str(error).lower()
    if "quota" in msg or "rate" in msg or "429" in msg:
        return "Rate limit exceeded. Please wait a moment and try again."
    if "api_key" in msg or "auth" in msg or "401" in msg or "403" in msg:
        return "Authentication failed. Check your GEMINI_API_KEY in .env."
    if "safety" in msg or "policy" in msg or "blocked" in msg:
        return "Request blocked by content policy. Try different images or instructions."
    if "not found" in msg or "404" in msg:
        return "Model not found. The selected model may not be available in your region."
    return f"API error: {error}"
