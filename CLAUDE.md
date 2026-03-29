# Person Insertion AI - Streamlit App Specification

## Project Overview
A Streamlit-based web application that allows users to insert people into photographs using Google's Gemini Nano Banana image generation models. The app loads API credentials from environment variables and provides toggle functionality for model selection. Placement instructions are given via a conversational chat interface — the full chat history is sent to Gemini each time so users can refine results iteratively.

## Security & Safety Notice
- **No obfuscation**: All code must be plain, readable Python. No encoded strings, no exec/eval of dynamic code, no base64-encoded logic.
- **No temp file execution**: Do not write scripts to temp directories and execute them. Image processing uses in-memory PIL/BytesIO only.
- **No shell commands**: Do not use subprocess, os.system, or any shell execution.
- This ensures the app does not trigger antivirus, EDR, or security tooling.

---

## UI/UX Design

### Layout Structure
```
┌────────────────────────────────────────────────────────────┐
│                      HEADER SECTION                        │
│  Title: "🎨 Person Insertion AI"                          │
│  Subtitle: "Add people to your photos using chat"         │
│  Model Toggle: [Nano Banana 2] ▼ [Nano Banana Pro]       │
│  Status Indicator: ✅ API Ready                            │
└────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────┐
│                   MAIN CONTENT AREA                        │
│                                                             │
│  ┌──────────────────────┐  ┌──────────────────────┐       │
│  │  UPLOAD SECTION 1    │  │  UPLOAD SECTION 2    │       │
│  │                      │  │                      │       │
│  │ Base Photo           │  │ Person to Insert     │       │
│  │ (with existing ppl)  │  │ (isolated or photo)  │       │
│  │                      │  │                      │       │
│  │ [Upload Area]        │  │ [Upload Area]        │       │
│  │ Shows preview        │  │ Shows preview        │       │
│  └──────────────────────┘  └──────────────────────┘       │
│                                                             │
│  ┌──────────────────────────────────────────────┐         │
│  │            CHAT INTERFACE                    │         │
│  │                                              │         │
│  │  [Chat history display]                      │         │
│  │  user: "place her on the left by the bench"  │         │
│  │  assistant: [thumbnail of result]            │         │
│  │  user: "move her slightly to the right"      │         │
│  │  assistant: [thumbnail of result]            │         │
│  │                                              │         │
│  │  ┌──────────────────────────────────────┐   │         │
│  │  │ Describe placement...                │   │         │
│  │  └──────────────────────────────────────┘   │         │
│  │                    [GENERATE] (send button)  │         │
│  └──────────────────────────────────────────────┘         │
│                                                             │
└────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────┐
│                   RESULTS SECTION                          │
│  (shown after each generation)                            │
│                                                             │
│  ┌──────────────────────┐  ┌──────────────────────┐       │
│  │      BEFORE          │  │       AFTER          │       │
│  │                      │  │                      │       │
│  │   [Base Image]       │  │  [Generated Image]   │       │
│  │                      │  │                      │       │
│  └──────────────────────┘  └──────────────────────┘       │
│                                                             │
│  [⬇️ Download] [🔄 Regenerate] [🗑️ Clear Chat]           │
│                                                             │
│  Generation Time: 5.2s | Model: Nano Banana 2             │
│                                                             │
└────────────────────────────────────────────────────────────┘
```

### Model Toggle Location
- **Top right of the main content area** (below the title)
- Toggle format: `[Nano Banana 2] ⚙️ [Nano Banana Pro]`
- Shows which model is currently selected
- Switching updates the UI with estimated generation time

### Color Scheme (Minimal & Clean)
- Background: Clean white/light gray
- Primary CTA Button: Vibrant blue/purple
- Secondary Buttons: Light gray with hover effect
- Text: Dark gray (#333)
- Accents: Green (success), Red (errors), Orange (warnings)

---

## Configuration

### Environment Variables (.env)
```
GEMINI_API_KEY=your_actual_api_key_here
```

**Loading:**
```python
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("GEMINI_API_KEY not found in .env file")
    st.stop()
```

### Model Toggle State
```python
if "selected_model" not in st.session_state:
    st.session_state.selected_model = "Nano Banana 2"

col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.session_state.selected_model = st.radio(
        "Select Model:",
        ["Nano Banana 2", "Nano Banana Pro"],
        horizontal=True,
        index=0 if st.session_state.selected_model == "Nano Banana 2" else 1
    )
```

**Model Mapping:**
- `"Nano Banana 2"` → `gemini-3.1-flash-image-preview`
- `"Nano Banana Pro"` → `gemini-3-pro-image-preview`

---

## File Structure

```
person_insertion_app/
│
├── app.py                      # Main Streamlit entry point
├── config.py                   # Configuration constants
├── gemini_handler.py           # Gemini API interactions
├── image_processor.py          # Image validation & conversion
├── .env                        # Environment variables (git ignored)
├── .env.example                # Example env template
├── requirements.txt            # Dependencies
├── .gitignore                  # Exclude .env, __pycache__
└── .streamlit/
    └── config.toml            # Streamlit settings
```

---

## Core Modules

### 1. **app.py** (Main Application)

**Responsibilities:**
- Initialize Streamlit page config
- Load API key from environment
- Manage session state
- Render header with model toggle
- Render upload sections (2 columns)
- Render chat interface
- Handle generation logic flow
- Display results with download/clear-chat buttons
- Show before/after comparison

**Key Functions:**
```python
def main():
    # Page config
    # Load API
    # Render header + model toggle
    # Render upload section
    # Render chat interface
    # Handle generate on chat submit
    # Display results

def render_header():
    # Title + subtitle
    # Model toggle (horizontal radio)
    # API status indicator

def render_upload_section():
    # Two-column layout
    # File uploaders with preview

def render_chat():
    # Display chat history (user messages + result thumbnails)
    # Chat input box
    # Generate button

def render_results():
    # Before/after comparison
    # Download button
    # Clear chat button
    # Metadata (time, model used)
```

---

### 2. **gemini_handler.py** (API Handler)

**Responsibilities:**
- Initialize Gemini client
- Build conversational multimodal prompt from chat history
- Call Gemini API with full chat context
- Handle API responses
- Error handling & retries

**Key Functions:**
```python
def initialize_client(api_key):
    # Configure genai
    # Return client

def build_prompt_from_history(chat_history):
    # Concatenate all prior user messages into a coherent instruction
    # Format: "Previous instructions: ... Latest instruction: ..."
    # Return formatted string

def compose_image(base_image_b64, person_image_b64, model_id, chat_history):
    # Takes two base64 images + full chat history
    # Builds prompt from entire conversation history
    # Calls Gemini with prompt + both images
    # Returns: {
    #   "image": base64_result,
    #   "generation_time": float,
    #   "model_used": string,
    #   "status": "success" | "error"
    # }

def handle_api_error(error):
    # Catch quota, auth, rate limit errors
    # Return user-friendly message
```

**API Call Structure:**
```python
prompt = build_prompt_from_history(chat_history)

response = client.models.generate_content(
    model=model_id,
    contents=[
        prompt,
        {"mime_type": "image/jpeg", "data": base_image_b64},
        {"mime_type": "image/jpeg", "data": person_image_b64}
    ]
)
```

**Prompt format built from chat history:**
```
You are compositing a person into a photograph.

Conversation history of placement instructions:
1. "place her on the left side near the bench"
2. "move her slightly to the right"
3. "make her a bit smaller"

Apply all instructions cumulatively. The latest instruction refines the previous result.
Insert the person from the second image into the base photo from the first image.
```

---

### 3. **image_processor.py** (Image Utilities)

**Responsibilities:**
- Validate uploaded images
- Convert PIL → base64 using in-memory BytesIO (no temp files)
- Convert base64 → PIL using in-memory BytesIO (no temp files)
- Handle image resizing if needed
- Check file size/format

**Key Functions:**
```python
def validate_image(uploaded_file):
    # Check format (JPG, PNG, WebP)
    # Check size (< 20MB)
    # Check dimensions (min/max)
    # Return: {"valid": bool, "error": str or None}

def image_to_base64(pil_image, format="JPEG"):
    # Convert PIL Image to base64 string using BytesIO (in-memory only)
    # Return base64 string

def base64_to_image(base64_string):
    # Convert base64 string to PIL Image using BytesIO (in-memory only)
    # Return PIL Image

def resize_image_if_needed(pil_image, max_dimension=2048):
    # Resize if exceeds max dimension
    # Maintain aspect ratio
    # Return PIL Image
```

---

### 4. **config.py** (Constants & Settings)

```python
# Model IDs
MODELS = {
    "Nano Banana 2": "gemini-3.1-flash-image-preview",
    "Nano Banana Pro": "gemini-3-pro-image-preview"
}

# Model Info
MODEL_INFO = {
    "Nano Banana 2": {
        "cost_per_image": "$0.045",
        "estimated_time": "5-10s",
        "max_resolution": "2K"
    },
    "Nano Banana Pro": {
        "cost_per_image": "$0.134",
        "estimated_time": "15-20s",
        "max_resolution": "4K"
    }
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
```

---

## Session State Management

```python
if "selected_model" not in st.session_state:
    st.session_state.selected_model = "Nano Banana 2"

if "base_image" not in st.session_state:
    st.session_state.base_image = None

if "person_image" not in st.session_state:
    st.session_state.person_image = None

if "generated_image" not in st.session_state:
    st.session_state.generated_image = None

# Chat history: list of {"role": "user"|"assistant", "content": str, "image": base64_str|None}
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "last_generation_time" not in st.session_state:
    st.session_state.last_generation_time = None

if "last_model_used" not in st.session_state:
    st.session_state.last_model_used = None
```

---

## Generation Flow

```
1. USER UPLOADS TWO IMAGES
   base_image = st.file_uploader("Upload base photo")
   person_image = st.file_uploader("Upload person to insert")

2. VALIDATE & PREVIEW
   if base_image and person_image:
       validate_image(base_image) → show preview
       validate_image(person_image) → show preview
       Enable chat interface

3. USER TYPES PLACEMENT INSTRUCTION IN CHAT
   e.g. "place her on the left side near the bench"
   → appended to chat_history as {"role": "user", "content": "..."}
   → user clicks Generate (or presses Enter)

4. GENERATION
   if generate triggered:
       → show spinner("Generating...")
       → start timer
       → call gemini_handler.compose_image(
            base_image_b64,
            person_image_b64,
            model_id,
            chat_history   ← full history passed each time
          )
       → stop timer
       → store result image in session_state
       → append to chat_history: {"role": "assistant", "content": "Generated", "image": result_b64}
       → show success message

5. DISPLAY RESULTS
   → show before/after side-by-side
   → show metadata (time, model, cost estimate)
   → show download button
   → show "Clear Chat" button to start over

6. ITERATIVE REFINEMENT
   → User types follow-up: "move her more to the right"
   → Full chat_history (including prior instructions) sent to Gemini again
   → New result shown, appended to chat
   → User can keep refining or clear chat to start fresh
```

---

## Error Handling & User Feedback

```
SCENARIO: API Key Missing
→ st.error("GEMINI_API_KEY not found in .env file")
→ App stops

SCENARIO: Invalid Image Upload
→ st.warning("Image must be JPG, PNG, or WebP (max 20MB)")
→ Allow retry

SCENARIO: API Rate Limit
→ st.error("Rate limit exceeded. Please try again in 60 seconds")
→ Show retry timer

SCENARIO: API Content Policy Violation
→ st.warning("This image was flagged by content policy. Try different images")
→ Allow retry

SCENARIO: Generation Success
→ st.success("✅ Image generated in 5.2s")
→ Show result in chat + before/after view

SCENARIO: Generation In Progress
→ with st.spinner("🔄 Generating composite image..."):
→ Show progress
```

---

## Dependencies

```txt
streamlit==1.28.1
google-generativeai==0.3.0
Pillow==10.0.0
python-dotenv==1.0.0
```

---

## .env.example

```
GEMINI_API_KEY=your_google_api_key_here
```

---

## Deployment Considerations

- **Local Development**: Run with `streamlit run app.py`
- **Streamlit Cloud**: Add secrets in `Settings > Secrets`
- **Docker**: Include Dockerfile for containerization
- **Rate Limiting**: Implement request throttling for multiple users

---

## Future Enhancements

1. User authentication (save favorite compositions)
2. Batch processing (multiple people per image)
3. Advanced pose control (skeleton overlay)
4. Real-time preview (drag-to-position)
5. Export options (different formats/resolutions)
6. Cost tracker (show $ spent on generations)
7. Image gallery/showcase of best results
8. Share directly to social media

---

## Testing Checklist

- [ ] API key loads correctly from .env
- [ ] Model toggle switches between Nano Banana 2 and Pro
- [ ] Image upload validation works
- [ ] Chat input sends instruction and triggers generation
- [ ] Full chat history is passed to Gemini on each generation
- [ ] Iterative refinement works (follow-up messages refine result)
- [ ] Results display properly in chat + before/after view
- [ ] Download button works
- [ ] Clear Chat resets conversation
- [ ] Error messages show for invalid inputs
- [ ] Session state persists during session
- [ ] No temp files written — all image processing in-memory (BytesIO)
- [ ] No obfuscated code, no shell execution, no eval/exec
