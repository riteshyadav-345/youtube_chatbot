# TubeTalk — YouTube Chatbot

A local Python web app for asking questions about a YouTube video's captions. Built with Streamlit, YouTube Transcript API, and Gemini.

## Run on Windows

Requires Python 3.10+ and a Gemini API key from https://aistudio.google.com/apikey.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env to add your GEMINI_API_KEY, or enter it in the app sidebar.
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open http://localhost:8501. Paste a YouTube URL, select **Load video**, and ask a question. Choose an answer format and response language in the sidebar. Follow-up questions retain recent conversation context. Loading a new source clears the conversation. Download answers as Markdown or captions as plain text.

Supports watch, youtu.be, Shorts, embed, and live video links. Caption language codes default to `en,hi` and can be changed in Advanced settings. If captions are unavailable, paste the video's URL and use **Paste a transcript**. Pasted transcripts can contain `[mm:ss]` timestamps for source links.

## How it works

The app fetches captions, attaches their timestamps, and sends the complete transcript with your question and up to eight recent messages to Gemini. It instructs the model to answer only from the supplied source, acknowledge missing information, and link supporting timestamps. No vector database is required. Transcripts above 300,000 characters are rejected explicitly; paste a shorter section instead. The default model is `gemini-flash-latest`; override `GEMINI_MODEL` or the sidebar field if needed.

## Limits and privacy

- Answers cover spoken captions, not the video's visual content. Captions and AI answers can contain errors, and citations are model generated; verify them against the video.
- YouTube may block automated caption requests, particularly from cloud hosting. Private, restricted, or captionless videos may not load. The pasted-transcript fallback remains available.
- Google receives your transcript, questions, and recent conversation when you submit a question. Gemini usage is subject to your account's quota and billing.
- Keys are held in the app session or read from your local `.env`; they are not written by the app. Keep `.env` and Streamlit secrets out of version control. Conversation data is kept in session memory and is lost when the session ends.
- This is a local prototype. Authentication, shared hosting, persistence, and per-user usage limits are future deployment work.

## Verify

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The tests mock external calls and do not require a key. Live caption and answer verification requires an accessible public video and a valid Gemini API key.

API references: [YouTube Transcript API](https://github.com/jdepoix/youtube-transcript-api), [Gemini generateContent](https://ai.google.dev/api/generate-content).
