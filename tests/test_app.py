import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


class AppTests(unittest.TestCase):
    def test_pasted_source_chat_and_clear(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=15).run()
        self.assertEqual(len(app.exception), 0)
        next(w for w in app.text_input if w.label == "YouTube video URL").set_value("https://youtu.be/dQw4w9WgXcQ").run()
        app.text_area[0].set_value("[0:00] Retrieval finds relevant documents. [0:10] Generation creates an answer.")
        next(w for w in app.button if w.label == "Use pasted transcript").click().run()
        self.assertEqual(len(app.exception), 0)
        self.assertIn("Retrieval", app.session_state["transcript"])
        next(w for w in app.text_input if w.label == "Gemini API key").set_value("test-key").run()
        with patch("chatbot.answer_question", return_value="Retrieval finds relevant documents."):
            app.chat_input[0].set_value("What is retrieval?").run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.session_state["messages"]), 2)
        next(w for w in app.button if w.label == "Clear conversation").click().run()
        self.assertEqual(app.session_state["messages"], [])
        self.assertIn("Retrieval", app.session_state["transcript"])


if __name__ == "__main__":
    unittest.main()
