import unittest
from unittest.mock import Mock, patch

from chatbot import ChatbotError, answer_question, timestamp, validate_transcript, video_id_from_url


class ChatbotTests(unittest.TestCase):
    def test_supported_links(self):
        for link in [
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=42",
            "https://youtu.be/dQw4w9WgXcQ?si=example",
            "youtube.com/shorts/dQw4w9WgXcQ",
            "https://m.youtube.com/live/dQw4w9WgXcQ",
            "https://youtube.com/embed/dQw4w9WgXcQ",
        ]:
            with self.subTest(link=link):
                self.assertEqual(video_id_from_url(link), "dQw4w9WgXcQ")

    def test_rejects_lookalike_hosts_and_invalid_ids(self):
        for link in ["https://youtube.com.evil.com/watch?v=dQw4w9WgXcQ", "https://evil.com/dQw4w9WgXcQ", "https://youtube.com/watch?v=short", "https://youtube.com/playlist?list=example", "file://youtube.com/watch?v=dQw4w9WgXcQ"]:
            with self.subTest(link=link), self.assertRaises(ChatbotError):
                video_id_from_url(link)

    def test_transcript_never_silently_truncated(self):
        for transcript in [" ", "x" * 300001]:
            with self.assertRaises(ChatbotError):
                validate_transcript(transcript)

    def test_timestamps(self):
        self.assertEqual(timestamp(3661.9), "1:01:01")
        self.assertEqual(timestamp(65), "1:05")

    @patch("chatbot.requests.post")
    def test_answer_sends_source_and_bounded_history(self, post):
        post.return_value = Mock(ok=True, status_code=200)
        post.return_value.json.return_value = {"candidates": [{"content": {"parts": [{"text": "Private reasoning", "thought": True}, {"text": "The answer"}]}, "finishReason": "STOP"}]}
        history = [{"role": "user", "content": str(i)} for i in range(20)]
        answer = answer_question("secret", "gemini-flash-latest", "[0:00] Hello", "Explain", "Table", "Hindi", "dQw4w9WgXcQ", history)
        self.assertEqual(answer, "The answer")
        kwargs = post.call_args.kwargs
        self.assertEqual(kwargs["headers"]["x-goog-api-key"], "secret")
        import json
        data = json.loads(kwargs["json"]["contents"][0]["parts"][0]["text"])
        self.assertEqual(data["transcript"], "[0:00] Hello")
        self.assertEqual(len(data["recent_conversation"]), 8)
        self.assertIn("Markdown table", kwargs["json"]["systemInstruction"]["parts"][0]["text"])

    @patch("chatbot.requests.post")
    def test_quota_and_empty_answer_errors(self, post):
        for status, data in [(429, {}), (200, {"candidates": []})]:
            with self.subTest(status=status), self.assertRaises(ChatbotError):
                post.return_value = Mock(status_code=status, ok=status == 200)
                post.return_value.json.return_value = data
                answer_question("key", "model", "hello", "question", "Summary", "English", "dQw4w9WgXcQ", [])


if __name__ == "__main__":
    unittest.main()
