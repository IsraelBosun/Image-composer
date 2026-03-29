# Model IDs
MODELS = {
    "Nano Banana 2": "gemini-3.1-flash-image-preview",
    "Nano Banana Pro": "gemini-3-pro-image-preview",
}

# Model Info
MODEL_INFO = {
    "Nano Banana 2": {
        "cost_per_image": "$0.045",
        "estimated_time": "5-10s",
        "max_resolution": "2K",
    },
    "Nano Banana Pro": {
        "cost_per_image": "$0.134",
        "estimated_time": "15-20s",
        "max_resolution": "4K",
    },
}

# Image constraints
MAX_IMAGE_SIZE = 20 * 1024 * 1024  # 20MB
ALLOWED_FORMATS = ["image/jpeg", "image/png", "image/webp"]
MIN_DIMENSION = 256
MAX_DIMENSION = 2048

# UI Settings
PAGE_TITLE = "Person Insertion AI"
PAGE_ICON = "🎨"
LAYOUT = "wide"
