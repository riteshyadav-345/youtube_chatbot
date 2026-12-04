# TubeTalk — YouTube Chatbot

A local Python web app for asking questions about a YouTube video's captions. Built with Streamlit, YouTube Transcript API, and Gemini.

## Run on Windows

Requires Python 3.10+ and a Gemini API key from https://aistudio.google.com/apikey.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env to add your GEMINI_API_KEY once, on the server.
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open http://localhost:8501. Paste a YouTube URL, select **Load video**, and ask a question. Choose an answer format and response language in the sidebar. Follow-up questions retain recent conversation context. Loading a new source clears the conversation. Download answers as Markdown or captions as plain text.

Supports watch, youtu.be, Shorts, embed, and live video links. Caption language codes default to `en,hi` and can be changed in Advanced settings. If captions are unavailable, paste the video's URL and use **Paste a transcript**. Pasted transcripts can contain `[mm:ss]` timestamps for source links.

## How it works

The app fetches captions, attaches their timestamps, and sends the complete transcript with your question and up to eight recent messages to Gemini. It instructs the model to answer only from the supplied source, acknowledge missing information, and link supporting timestamps. No vector database is required. Transcripts above 300,000 characters are rejected explicitly; paste a shorter section instead. The default model is `gemini-flash-latest`; override the server's `GEMINI_MODEL` setting if needed.

## Configure the API key once

Visitors never enter or see an API key. The app owner configures `GEMINI_API_KEY` on the server using an environment variable or local `.env`. Alternatively, create `.streamlit/secrets.toml`, or enter the following in your hosting provider's Streamlit Secrets settings:

```toml
GEMINI_API_KEY = "your-real-key"
GEMINI_MODEL = "gemini-flash-latest"
```

Nonempty environment variables (including values loaded from `.env`) take precedence over Streamlit secrets. Restart the app after changing configuration. If no key is configured, visitors can load transcripts, but chat is disabled with a service-unavailable message. The placeholder from `.env.example` does not enable chat. Both `.env` and `.streamlit/secrets.toml` are ignored by Git; never put your real key in source code. See [Streamlit secrets management](https://docs.streamlit.io/develop/concepts/connections/secrets-management).

## Limits and privacy

- Answers cover spoken captions, not the video's visual content. Captions and AI answers can contain errors, and citations are model generated; verify them against the video.
- YouTube may block automated caption requests, particularly from cloud hosting. Private, restricted, or captionless videos may not load. The pasted-transcript fallback remains available.
- Google receives your transcript, questions, and recent conversation when you submit a question. All visitors use the app owner's Gemini quota and billing.
- The server reads the API key from environment variables, local `.env`, or Streamlit secrets. It is never rendered in a browser widget. Keep `.env` and Streamlit secrets out of version control. Conversation data is kept in session memory and is lost when the session ends.
- This is a local prototype. Authentication, shared hosting, persistence, and per-user usage limits are future deployment work.

## Verify

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The tests mock external calls and do not require a key. Live caption and answer verification requires an accessible public video and a valid Gemini API key.

API references: [YouTube Transcript API](https://github.com/jdepoix/youtube-transcript-api), [Gemini generateContent](https://ai.google.dev/api/generate-content).
