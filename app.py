import io
import os

import streamlit as st
from dotenv import load_dotenv

import gemini_handler
import image_processor
from config import MODEL_INFO, MODELS, PAGE_ICON, PAGE_TITLE

# ── Page config ────────────────────────────────────────────────────────────
st.set_page_config(page_title=PAGE_TITLE, page_icon=PAGE_ICON, layout="wide")

# ── Load API key ───────────────────────────────────────────────────────────
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    st.error("GEMINI_API_KEY not found. Add it to your .env file.")
    st.stop()

gemini_handler.initialize_client(api_key)


# ── Session state ──────────────────────────────────────────────────────────
def init_session_state():
    defaults = {
        "selected_model": "Nano Banana 2",
        "base_image": None,
        "person_image": None,
        "generated_image": None,
        "chat_history": [],
        "last_generation_time": None,
        "last_model_used": None,
        "token_usage": {"prompt": 0, "output": 0, "total": 0},
        "theme": "dark",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


init_session_state()


# ── Theme vars ─────────────────────────────────────────────────────────────
DARK = {
    "bg":        "#0A0A0F",
    "card":      "#18181B",
    "border":    "#27272A",
    "border2":   "#3F3F46",
    "text":      "#E4E4E7",
    "muted":     "#71717A",
    "subtle":    "#52525B",
    "input_bg":  "#09090B",
    "badge_bg":  "#14532D22",
    "badge_bdr": "#166534",
    "badge_txt": "#4ADE80",
    "model_sel": "#4C1D95",
    "model_bdr": "#7C3AED",
    "model_txt": "#DDD6FE",
    "toggle_ico": "☀️",
    "toggle_lbl": "Light mode",
}
LIGHT = {
    "bg":        "#F8F8FC",
    "card":      "#FFFFFF",
    "border":    "#E4E4E7",
    "border2":   "#D4D4D8",
    "text":      "#18181B",
    "muted":     "#71717A",
    "subtle":    "#A1A1AA",
    "input_bg":  "#F4F4F5",
    "badge_bg":  "#F0FDF4",
    "badge_bdr": "#86EFAC",
    "badge_txt": "#16A34A",
    "model_sel": "#EDE9FE",
    "model_bdr": "#7C3AED",
    "model_txt": "#5B21B6",
    "toggle_ico": "🌙",
    "toggle_lbl": "Dark mode",
}


def T():
    return DARK if st.session_state.theme == "dark" else LIGHT


# ── CSS injection ──────────────────────────────────────────────────────────
def inject_css():
    t = T()
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
}}

.stApp {{
    background: {t['bg']};
    color: {t['text']};
}}

/* Hide Streamlit chrome */
#MainMenu, footer, header {{ visibility: hidden; }}

.block-container {{
    padding: 1.5rem 2rem 6rem;
    max-width: 1100px;
    margin: 0 auto;
}}

/* ── Header ── */
.app-logo {{
    font-size: 1.45rem;
    font-weight: 700;
    background: linear-gradient(135deg, #A78BFA, #60A5FA);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: -0.3px;
    line-height: 1.2;
}}
.app-tagline {{
    font-size: 0.78rem;
    color: {t['muted']};
    margin-top: 3px;
}}
.api-badge {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: {t['badge_bg']};
    border: 1px solid {t['badge_bdr']};
    color: {t['badge_txt']};
    font-size: 0.72rem;
    font-weight: 500;
    padding: 4px 10px;
    border-radius: 999px;
    white-space: nowrap;
}}

/* ── Section labels ── */
.section-title {{
    font-size: 0.95rem;
    font-weight: 600;
    color: {t['text']};
    margin-bottom: 3px;
}}
.section-sub {{
    font-size: 0.78rem;
    color: {t['muted']};
    margin-bottom: 0.65rem;
}}
.compare-label {{
    font-size: 0.7rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: {t['muted']};
    margin-bottom: 0.35rem;
}}

/* ── Upload zones ── */
[data-testid="stFileUploader"] {{
    background: {t['input_bg']};
    border: 1.5px dashed {t['border2']};
    border-radius: 12px;
    padding: 0.5rem 0.75rem;
    transition: border-color 0.2s;
}}
[data-testid="stFileUploader"]:hover {{
    border-color: #A78BFA;
}}

/* ── Images: cap size so they don't take over the page ── */
[data-testid="stImage"] img {{
    max-height: 260px;
    width: 100%;
    object-fit: contain;
    border-radius: 10px;
    border: 1px solid {t['border']};
    background: {t['input_bg']};
}}

/* ── Model radio ── */
[data-testid="stRadio"] > div {{
    display: flex;
    gap: 0.4rem;
    flex-direction: row !important;
    flex-wrap: wrap;
}}
[data-testid="stRadio"] label {{
    background: {t['card']};
    border: 1px solid {t['border2']};
    border-radius: 8px;
    padding: 5px 12px;
    font-size: 0.8rem;
    font-weight: 500;
    cursor: pointer;
    color: {t['muted']};
    transition: all 0.15s;
}}
[data-testid="stRadio"] label:has(input:checked) {{
    background: {t['model_sel']};
    border-color: {t['model_bdr']};
    color: {t['model_txt']};
}}

/* ── Chat messages ── */
[data-testid="stChatMessage"] {{
    background: {t['card']} !important;
    border: 1px solid {t['border']} !important;
    border-radius: 12px !important;
    padding: 0.65rem 0.9rem !important;
    margin-bottom: 0.4rem !important;
}}

/* ── Chat input: centered, normal height ── */
[data-testid="stBottomBlockContainer"] {{
    background: {t['bg']};
    padding: 0.75rem 2rem 1rem;
}}
[data-testid="stChatInput"] {{
    max-width: 720px;
    margin: 0 auto;
}}
[data-testid="stChatInput"] textarea {{
    background: {t['card']} !important;
    border: 1px solid {t['border2']} !important;
    border-radius: 12px !important;
    color: {t['text']} !important;
    font-size: 0.875rem !important;
    min-height: 44px !important;
    max-height: 120px !important;
    resize: none !important;
    padding: 10px 14px !important;
}}
[data-testid="stChatInput"] textarea:focus {{
    border-color: #7C3AED !important;
    box-shadow: 0 0 0 3px #7C3AED22 !important;
}}

/* ── Buttons ── */
.stButton > button {{
    background: linear-gradient(135deg, #7C3AED, #4F46E5);
    border: none;
    border-radius: 10px;
    color: white;
    font-weight: 600;
    font-size: 0.82rem;
    padding: 0.5rem 1.1rem;
    transition: opacity 0.15s, transform 0.1s;
    white-space: nowrap;
}}
.stButton > button:hover {{
    opacity: 0.85;
    transform: translateY(-1px);
}}
/* Theme toggle button — ghost style */
div[data-testid="column"]:last-child .stButton > button {{
    background: {t['card']};
    border: 1px solid {t['border2']};
    color: {t['text']};
    font-size: 0.8rem;
}}
.stDownloadButton > button {{
    background: {t['card']};
    border: 1px solid {t['border2']};
    border-radius: 10px;
    color: {t['muted']};
    font-weight: 500;
    font-size: 0.82rem;
    padding: 0.5rem 1.1rem;
    transition: all 0.15s;
}}
.stDownloadButton > button:hover {{
    border-color: #A78BFA;
    color: #A78BFA;
}}

/* ── Metrics ── */
[data-testid="stMetric"] {{
    background: {t['card']};
    border: 1px solid {t['border']};
    border-radius: 12px;
    padding: 0.8rem 1rem;
}}
[data-testid="stMetricLabel"] {{ color: {t['muted']}; font-size: 0.73rem; }}
[data-testid="stMetricValue"] {{ color: {t['text']}; font-size: 1.3rem; font-weight: 700; }}

/* ── Divider ── */
hr {{ border-color: {t['border']} !important; margin: 1rem 0 !important; }}

/* ── Alert ── */
[data-testid="stAlert"] {{
    border-radius: 10px;
    font-size: 0.83rem;
}}

/* ── Mobile responsive ── */
@media (max-width: 768px) {{
    .block-container {{
        padding: 1rem 1rem 5rem;
    }}
    /* Stack columns */
    [data-testid="stHorizontalBlock"] > [data-testid="column"] {{
        width: 100% !important;
        flex: 1 1 100% !important;
        min-width: 100% !important;
    }}
    .app-logo {{ font-size: 1.1rem; }}
    [data-testid="stImage"] img {{ max-height: 200px; }}
    [data-testid="stBottomBlockContainer"] {{ padding: 0.5rem 1rem 0.75rem; }}
    [data-testid="stChatInput"] {{ max-width: 100%; }}
}}
</style>
""", unsafe_allow_html=True)


# ── Header ─────────────────────────────────────────────────────────────────
def render_header():
    t = T()
    col_brand, col_model, col_right = st.columns([3, 3, 1], gap="small")

    with col_brand:
        st.markdown(f"""
        <div style="padding-top:4px">
            <div class="app-logo">🎨 Person Insertion AI</div>
            <div class="app-tagline">Drop two photos. Chat to place. Done.</div>
        </div>
        """, unsafe_allow_html=True)

    with col_model:
        st.markdown("<div style='padding-top:2px'>", unsafe_allow_html=True)
        selected = st.radio(
            "_model",
            list(MODELS.keys()),
            horizontal=True,
            index=list(MODELS.keys()).index(st.session_state.selected_model),
            label_visibility="collapsed",
        )
        st.session_state.selected_model = selected
        info = MODEL_INFO[selected]
        st.markdown(
            f'<div style="font-size:0.72rem;color:{t["subtle"]};margin-top:3px">'
            f'⚡ {info["estimated_time"]} &nbsp;·&nbsp; 💰 {info["cost_per_image"]} &nbsp;·&nbsp; 🖼 {info["max_resolution"]}'
            f'</div>',
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col_right:
        st.markdown("<div style='padding-top:4px;text-align:right'>", unsafe_allow_html=True)
        st.markdown(f'<span class="api-badge">● API Ready</span>', unsafe_allow_html=True)
        if st.button(t["toggle_ico"], help=t["toggle_lbl"], key="theme_toggle"):
            st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)


# ── Upload section ─────────────────────────────────────────────────────────
def render_upload_section():
    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown('<div class="section-title">Base Photo</div><div class="section-sub">The scene you want to place someone into</div>', unsafe_allow_html=True)
        base_file = st.file_uploader(
            "base", type=["jpg", "jpeg", "png", "webp"],
            key="base_uploader", label_visibility="collapsed",
        )
        if base_file:
            img, err = image_processor.load_uploaded_image(base_file)
            if err:
                st.warning(f"⚠️ {err}")
                st.session_state.base_image = None
            else:
                st.session_state.base_image = img
                st.image(img, use_column_width=True)
        elif st.session_state.base_image:
            st.image(st.session_state.base_image, use_column_width=True)

    with col2:
        st.markdown('<div class="section-title">Person to Insert</div><div class="section-sub">The person you want to composite in</div>', unsafe_allow_html=True)
        person_file = st.file_uploader(
            "person", type=["jpg", "jpeg", "png", "webp"],
            key="person_uploader", label_visibility="collapsed",
        )
        if person_file:
            img, err = image_processor.load_uploaded_image(person_file)
            if err:
                st.warning(f"⚠️ {err}")
                st.session_state.person_image = None
            else:
                st.session_state.person_image = img
                st.image(img, use_column_width=True)
        elif st.session_state.person_image:
            st.image(st.session_state.person_image, use_column_width=True)


# ── Chat interface ─────────────────────────────────────────────────────────
def render_chat():
    t = T()
    both_uploaded = (
        st.session_state.base_image is not None
        and st.session_state.person_image is not None
    )

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">💬 Placement Chat</div>', unsafe_allow_html=True)
    st.markdown("<div style='margin-bottom:0.75rem'></div>", unsafe_allow_html=True)

    if not both_uploaded:
        st.markdown(
            f'<div style="color:{t["subtle"]};font-size:0.85rem;padding:0.5rem 0">'
            f'Upload both images above to start chatting about placement.</div>',
            unsafe_allow_html=True,
        )
        return

    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            with st.chat_message("user"):
                st.write(msg["content"])
        else:
            with st.chat_message("assistant"):
                if msg.get("image"):
                    result_img = image_processor.base64_to_image(msg["image"])
                    st.image(result_img, use_column_width=True)
                if msg.get("meta"):
                    st.markdown(
                        f'<div style="font-size:0.72rem;color:{t["muted"]};margin-top:3px">{msg["meta"]}</div>',
                        unsafe_allow_html=True,
                    )
                if msg.get("error"):
                    st.error(msg["error"])

    user_input = st.chat_input("Describe placement... e.g. 'put her on the left near the bench'")

    if user_input:
        st.session_state.chat_history.append(
            {"role": "user", "content": user_input, "image": None}
        )
        model_id = MODELS[st.session_state.selected_model]
        base_b64 = image_processor.image_to_base64(st.session_state.base_image)
        person_b64 = image_processor.image_to_base64(st.session_state.person_image)

        with st.spinner("Generating composite..."):
            result = gemini_handler.compose_image(
                base_b64, person_b64, model_id, st.session_state.chat_history
            )

        if result["status"] == "success":
            st.session_state.generated_image = image_processor.base64_to_image(result["image"])
            st.session_state.last_generation_time = result["generation_time"]
            st.session_state.last_model_used = result["model_used"]
            if result.get("tokens"):
                tok = result["tokens"]
                st.session_state.token_usage["prompt"] += tok["prompt"]
                st.session_state.token_usage["output"] += tok["output"]
                st.session_state.token_usage["total"] += tok["total"]
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": "Generated",
                "image": result["image"],
                "meta": f"Generated in {result['generation_time']}s · {st.session_state.selected_model}",
                "error": None,
            })
        else:
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": "Error",
                "image": None,
                "meta": None,
                "error": result["error_message"],
            })
        st.rerun()


# ── Results section ────────────────────────────────────────────────────────
def render_results():
    t = T()
    if st.session_state.generated_image is None:
        return

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">📸 Latest Result</div>', unsafe_allow_html=True)
    st.markdown("<div style='margin-bottom:0.75rem'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown('<div class="compare-label">Before</div>', unsafe_allow_html=True)
        st.image(st.session_state.base_image, use_column_width=True)
    with col2:
        st.markdown('<div class="compare-label">After</div>', unsafe_allow_html=True)
        st.image(st.session_state.generated_image, use_column_width=True)

    st.markdown("<div style='margin-top:0.75rem'></div>", unsafe_allow_html=True)

    btn1, btn2, *_ = st.columns([1, 1, 4])
    with btn1:
        buf = io.BytesIO()
        st.session_state.generated_image.save(buf, format="PNG")
        st.download_button(
            label="⬇️ Download",
            data=buf.getvalue(),
            file_name="composite_result.png",
            mime="image/png",
        )
    with btn2:
        if st.button("🗑️ Clear"):
            st.session_state.chat_history = []
            st.session_state.generated_image = None
            st.session_state.last_generation_time = None
            st.session_state.last_model_used = None
            st.session_state.token_usage = {"prompt": 0, "output": 0, "total": 0}
            st.rerun()

    tok = st.session_state.token_usage
    if tok["total"] > 0:
        st.markdown("<div style='margin-top:1rem'></div>", unsafe_allow_html=True)
        m1, m2, m3, _ = st.columns([1, 1, 1, 3])
        m1.metric("Prompt Tokens", f"{tok['prompt']:,}")
        m2.metric("Output Tokens", f"{tok['output']:,}")
        m3.metric("Session Total", f"{tok['total']:,}")


# ── Main ───────────────────────────────────────────────────────────────────
def main():
    inject_css()
    render_header()
    render_upload_section()
    render_chat()
    render_results()


if __name__ == "__main__":
    main()
