import base64
import io

from PIL import Image

from config import ALLOWED_FORMATS, MAX_IMAGE_SIZE, MAX_DIMENSION, MIN_DIMENSION


def validate_image(uploaded_file):
    """Validate uploaded image format, size, and dimensions."""
    if uploaded_file is None:
        return {"valid": False, "error": "No file provided"}

    if uploaded_file.type not in ALLOWED_FORMATS:
        return {
            "valid": False,
            "error": f"Format not supported. Use JPG, PNG, or WebP.",
        }

    if uploaded_file.size > MAX_IMAGE_SIZE:
        return {"valid": False, "error": "File exceeds 20MB limit."}

    try:
        img = Image.open(uploaded_file)
        w, h = img.size
        if w < MIN_DIMENSION or h < MIN_DIMENSION:
            return {
                "valid": False,
                "error": f"Image too small. Minimum {MIN_DIMENSION}x{MIN_DIMENSION}px.",
            }
        uploaded_file.seek(0)
        return {"valid": True, "error": None, "image": img}
    except Exception as e:
        return {"valid": False, "error": f"Could not open image: {e}"}


def image_to_base64(pil_image, fmt="JPEG"):
    """Convert PIL Image to base64 string using in-memory BytesIO."""
    if pil_image.mode in ("RGBA", "P") and fmt == "JPEG":
        pil_image = pil_image.convert("RGB")
    buffer = io.BytesIO()
    pil_image.save(buffer, format=fmt)
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def base64_to_image(base64_string):
    """Convert base64 string to PIL Image using in-memory BytesIO."""
    data = base64.b64decode(base64_string)
    return Image.open(io.BytesIO(data))


def resize_image_if_needed(pil_image, max_dimension=MAX_DIMENSION):
    """Resize image if either dimension exceeds max_dimension, preserving aspect ratio."""
    w, h = pil_image.size
    if w <= max_dimension and h <= max_dimension:
        return pil_image
    ratio = min(max_dimension / w, max_dimension / h)
    new_w, new_h = int(w * ratio), int(h * ratio)
    return pil_image.resize((new_w, new_h), Image.LANCZOS)


def load_uploaded_image(uploaded_file):
    """Validate, resize, and return a PIL image from a Streamlit UploadedFile."""
    result = validate_image(uploaded_file)
    if not result["valid"]:
        return None, result["error"]
    img = result["image"]
    img = resize_image_if_needed(img)
    uploaded_file.seek(0)
    return img, None
