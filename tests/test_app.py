import unittest
import os
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


class AppTests(unittest.TestCase):
    def setUp(self):
        dotenv_patch = patch("dotenv.load_dotenv")
        dotenv_patch.start()
        self.addCleanup(dotenv_patch.stop)
        env_patch = patch.dict(os.environ, {"GEMINI_API_KEY": "test-server-key"})
        env_patch.start()
        self.addCleanup(env_patch.stop)

    def test_pasted_source_chat_and_clear(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=15).run()
        self.assertEqual(len(app.exception), 0)
        next(w for w in app.text_input if w.label == "YouTube video URL").set_value("https://youtu.be/dQw4w9WgXcQ").run()
        app.text_area[0].set_value("[0:00] Retrieval finds relevant documents. [0:10] Generation creates an answer.")
        next(w for w in app.button if w.label == "Use pasted transcript").click().run()
        self.assertEqual(len(app.exception), 0)
        self.assertIn("Retrieval", app.session_state["transcript"])
        self.assertFalse(any("API key" in w.label for w in app.text_input))
        self.assertFalse(app.chat_input[0].disabled)
        with patch("chatbot.answer_question", return_value="Retrieval finds relevant documents.") as answer:
            app.chat_input[0].set_value("What is retrieval?").run()
        self.assertEqual(answer.call_args.args[0], "test-server-key")
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.session_state["messages"]), 2)
        next(w for w in app.button if w.label == "Clear conversation").click().run()
        self.assertEqual(app.session_state["messages"], [])
        self.assertIn("Retrieval", app.session_state["transcript"])

    def test_streamlit_secret_is_used_without_exposing_key(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": ""}):
            app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"))
            app.secrets["GEMINI_API_KEY"] = "hosted-secret-key"
            app.run()
            self.assertEqual(len(app.exception), 0)
            self.assertFalse(any("API key" in w.label for w in app.text_input))
            app.session_state["transcript"] = "Example transcript"
            app.session_state["video_id"] = "dQw4w9WgXcQ"
            app.run()
            self.assertFalse(app.chat_input[0].disabled)
            with patch("chatbot.answer_question", return_value="Example answer") as answer:
                app.chat_input[0].set_value("Explain this").run()
            self.assertEqual(answer.call_args.args[0], "hosted-secret-key")

    def test_missing_key_disables_chat_without_crashing(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": ""}):
            app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
            app.session_state["transcript"] = "Example transcript"
            app.session_state["video_id"] = "dQw4w9WgXcQ"
            app.run()
            self.assertEqual(len(app.exception), 0)
            self.assertTrue(app.chat_input[0].disabled)
            self.assertTrue(any("temporarily unavailable" in info.value for info in app.info))


if __name__ == "__main__":
    unittest.main()
