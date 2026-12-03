import unittest
from unittest.mock import patch

import translator


class TranslatorRoutesTests(unittest.TestCase):
    def setUp(self):
        translator.app.config["TESTING"] = True
        self.client = translator.app.test_client()

    def test_home_page_renders_language_choices(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Kannada", response.data)
        self.assertIn(b"Download MP3", response.data)

    @patch("translator.requests.get")
    def test_translate_uses_google_and_returns_kannada(self, get):
        get.return_value.json.return_value = [
            [["ಶುಭೋದಯ", "Good morning", None, None, 3]],
            None,
            "en",
        ]
        get.return_value.raise_for_status.return_value = None

        response = self.client.post(
            "/api/translate",
            json={"text": "Good morning", "source": "en", "target": "kn"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"translation": "ಶುಭೋದಯ"})
        self.assertIn("translate.googleapis.com", get.call_args.args[0])
        self.assertEqual(
            get.call_args.kwargs["params"],
            {"client": "gtx", "sl": "en", "tl": "kn", "dt": "t", "q": "Good morning"},
        )

    def test_translate_rejects_unsupported_language(self):
        response = self.client.post(
            "/api/translate",
            json={"text": "Hello", "source": "en", "target": "xx"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("supported", response.get_json()["error"])

    @patch("translator.requests.get")
    def test_translate_rejects_non_kannada_script_for_kannada_target(self, get):
        get.return_value.json.return_value = [
            [["வணக்கம்", "Hello", None, None, 3]],
            None,
            "en",
        ]
        get.return_value.raise_for_status.return_value = None

        response = self.client.post(
            "/api/translate",
            json={"text": "Hello", "source": "en", "target": "kn"},
        )

        self.assertEqual(response.status_code, 502)
        self.assertIn("Kannada script", response.get_json()["error"])

    def test_translate_rejects_non_object_request(self):
        response = self.client.post("/api/translate", json=["not", "an", "object"])

        self.assertEqual(response.status_code, 400)

    @patch("translator.gTTS")
    def test_speech_returns_downloadable_audio(self, tts):
        tts.return_value.write_to_fp.side_effect = lambda output: output.write(b"fake mp3")
        response = self.client.post(
            "/api/speech",
            json={"text": "Hello", "language": "kn"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "audio/mpeg")
        self.assertEqual(response.data, b"fake mp3")
        tts.assert_called_once_with(text="Hello", lang="kn")

    def test_speech_requires_text(self):
        response = self.client.post("/api/speech", json={"text": "", "language": "kn"})

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
