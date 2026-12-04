"""Run with: python -m streamlit run app.py"""

import os

import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError

from chatbot import ChatbotError, FORMATS, answer_question, fetch_transcript, validate_transcript, video_id_from_url

load_dotenv()


def server_setting(name, default=""):
    """Read server configuration without creating browser widgets for secrets."""
    value = os.getenv(name, "").strip()
    if not value:
        try:
            value = str(st.secrets.get(name, "")).strip()
        except (FileNotFoundError, StreamlitSecretNotFoundError):
            value = ""
    return value or default


api_key = server_setting("GEMINI_API_KEY")
if api_key == "your_gemini_api_key_here":
    api_key = ""
model = server_setting("GEMINI_MODEL", "gemini-flash-latest")
st.set_page_config(page_title="TubeTalk · Ask your video", page_icon="▶", layout="wide")
st.markdown("""<style>
.stApp {background: #0d111b;}
.block-container {max-width: 1120px; padding-top: 2.5rem;}
h1 {letter-spacing: -0.045em; font-size: 3.2rem !important;}
[data-testid="stSidebar"] {background: #151b29;}
[data-testid="stChatMessage"] {background: #171e2d; border: 1px solid #283249; border-radius: 16px;}
.eyebrow {color: #9eaaff; font-size: .9rem; font-weight: 650; letter-spacing: .14em;}
.subtitle {color: #b2bed1; font-size: 1.1rem; margin-bottom: 1.8rem;}
</style>""", unsafe_allow_html=True)

for key, default in {"messages": [], "transcript": "", "video_id": "", "source_label": "", "pending_question": None}.items():
    if key not in st.session_state:
        st.session_state[key] = default

with st.sidebar:
    st.markdown("## ▶ TubeTalk")
    st.caption("A conversation with your next great idea.")
    st.divider()
    st.caption("Questions and the transcript are sent to Google when you ask a question.")
    output_format = st.selectbox("Answer format", list(FORMATS))
    language = st.selectbox("Answer language", ["English", "Hindi", "Hinglish", "Spanish", "French", "German"])
    with st.expander("Advanced settings"):
        caption_languages = st.text_input("Caption language codes, in order", "en,hi")
        st.caption("For example: en, hi, es. Captions must exist in one of these languages.")
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_question = None
        st.rerun()
    st.divider()
    st.caption("Answers use captions, so they may miss details shown only on screen. Check linked sources for important details.")

st.markdown('<div class="eyebrow">WATCH LESS. UNDERSTAND MORE.</div>', unsafe_allow_html=True)
st.title("Your video. Your questions.")
st.markdown('<div class="subtitle">Turn a YouTube video into answers, useful notes, and clear takeaways.</div>', unsafe_allow_html=True)

url_col, action_col = st.columns([4, 1], vertical_alignment="bottom")
url = url_col.text_input("YouTube video URL", placeholder="https://www.youtube.com/watch?v=…")
load = action_col.button("Load video", type="primary", use_container_width=True)

with st.expander("Can't access captions? Paste a transcript"):
    st.caption("Paste captions or notes for the URL above. Include [mm:ss] timestamps if you want source links. Loading a new source clears the chat.")
    with st.form("manual_transcript"):
        manual = st.text_area("Video transcript", height=160, max_chars=300000)
        use_manual = st.form_submit_button("Use pasted transcript")

if load or use_manual:
    try:
        selected_id = video_id_from_url(url)
        with st.spinner("Preparing your video…"):
            if use_manual:
                transcript, source_label = validate_transcript(manual), "Pasted transcript"
            else:
                codes = [code.strip() for code in caption_languages.split(",") if code.strip()]
                if not codes:
                    raise ChatbotError("Enter at least one caption language code in Advanced settings.")
                transcript, detected_language = fetch_transcript(selected_id, codes)
                source_label = f"YouTube captions · {detected_language}"
        st.session_state.update(transcript=transcript, video_id=selected_id, source_label=source_label, messages=[], pending_question=None)
        st.rerun()
    except ChatbotError as exc:
        st.error(str(exc))

if st.session_state.transcript:
    video_col, source_col = st.columns([1, 2])
    with video_col:
        st.video(f"https://www.youtube.com/watch?v={st.session_state.video_id}")
    with source_col:
        st.success("Your video is ready. Ask anything about its transcript.")
        st.caption(f"{st.session_state.source_label} · {len(st.session_state.transcript.split()):,} words")
        with st.expander("Read source transcript"):
            st.text(st.session_state.transcript)
        st.download_button("Download transcript", st.session_state.transcript, "transcript.txt", "text/plain")

    if not st.session_state.messages:
        st.markdown("#### Start with a question")
        starters = ["Summarize this video", "What are the key takeaways?", "Explain the main ideas simply"]
        for col, starter in zip(st.columns(3), starters):
            if col.button(starter, use_container_width=True, disabled=not api_key):
                st.session_state.pending_question = starter

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if not api_key:
        st.info("Chat is temporarily unavailable. Please contact the app owner or try again later.")
    question = st.chat_input("Ask about this video…", disabled=not api_key, max_chars=4000)
    question = question or st.session_state.pending_question
    st.session_state.pending_question = None
    if question:
        with st.chat_message("user"):
            st.markdown(question)
        try:
            with st.chat_message("assistant"), st.spinner("Reading between the timestamps…"):
                answer = answer_question(api_key, model, st.session_state.transcript, question, output_format, language, st.session_state.video_id, st.session_state.messages)
                st.markdown(answer)
            st.session_state.messages.extend([{"role": "user", "content": question}, {"role": "assistant", "content": answer}])
            st.rerun()
        except ChatbotError as exc:
            st.error(str(exc))
            st.caption("Your previous conversation is saved. Submit your question again to retry.")
    if st.session_state.messages:
        export = "\n\n".join(f"## {m['role'].title()}\n\n{m['content']}" for m in st.session_state.messages)
        st.download_button("Download conversation", export, "video-conversation.md", "text/markdown")
else:
    st.markdown("---")
    for col, title, detail in zip(st.columns(3), ["Bring a video", "Ask your way", "Keep what matters"], ["Paste a YouTube link to load its captions.", "Ask follow-up questions and choose your answer format.", "Follow timestamped sources and download your notes."]):
        with col:
            st.markdown(f"#### {title}")
            st.write(detail)
