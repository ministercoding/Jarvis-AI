"""Entry-point regression tests; no real microphone, disk memory or network."""
import contextlib
import io
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import MagicMock, Mock, patch

SCRIPT = Path(__file__).with_name("Jarvis AI.py")


class JarvisModesTests(unittest.TestCase):
    def run_jarvis(self, commands, args=(), recognition=None, memory=None):
        ollama = Mock()
        ollama.chat.return_value = {"message": {"content": "Ahoj"}}
        ollama.embeddings.return_value = {"embedding": [0.1]}
        speech = Mock()
        speech.init.return_value = Mock()
        modules = {
            "ollama": ollama,
            "speech_recognition": recognition,
            "chromadb": memory,
            "pyttsx3": speech if recognition is not None else None,
        }
        output = io.StringIO()
        with patch.dict(sys.modules, modules), \
             patch("sys.argv", [str(SCRIPT), *args]), \
             patch("builtins.input", side_effect=commands), \
             patch("threading.Thread"), \
             contextlib.redirect_stdout(output):
            runpy.run_path(str(SCRIPT), run_name="__main__")
        return output.getvalue(), ollama, speech

    def fake_recognition(self):
        sr = MagicMock()
        sr.WaitTimeoutError = type("WaitTimeoutError", (Exception,), {})
        sr.UnknownValueError = type("UnknownValueError", (Exception,), {})
        sr.RequestError = type("RequestError", (Exception,), {})
        sr.Recognizer.return_value.recognize_google.return_value = "Jak se máš?"
        return sr

    def test_text_default_with_memory_no_audio_import(self):
        memory = Mock()
        collection = memory.PersistentClient.return_value.get_or_create_collection.return_value
        collection.query.return_value = {"documents": [[]]}
        output, ollama, speech = self.run_jarvis(["Ahoj", "/konec"], memory=memory)
        self.assertIn("Výchozí režim: text", output)
        self.assertIn("Jarvis: Ahoj", output)
        self.assertIn("Paměť: zapnuta", output)
        ollama.chat.assert_called_once()
        collection.query.assert_called_once()
        collection.add.assert_called_once()
        speech.init.assert_not_called()

    def test_no_memory_no_audio(self):
        output, ollama, speech = self.run_jarvis(["Ahoj", "/konec"], ["--bez-pameti"])
        self.assertIn("Paměť: vypnuta", output)
        ollama.chat.assert_called_once()
        ollama.embeddings.assert_not_called()
        speech.init.assert_not_called()

    def test_single_voice_turn_returns_to_text(self):
        sr = self.fake_recognition()
        output, ollama, speech = self.run_jarvis(
            ["ahoj", "/hlas", "další dotaz", "/konec"], ["--bez-pameti"], recognition=sr)
        sr.Microphone.assert_called_once()
        rec = sr.Recognizer.return_value
        rec.listen.assert_called_once()
        rec.recognize_google.assert_called_once_with(rec.listen.return_value, language="cs-CZ")
        speech.init.return_value.say.assert_called_once_with("Ahoj")
        self.assertEqual(ollama.chat.call_count, 3)
        self.assertIn("odeslána Googlu", output)
        self.assertIn("Identita mluvčího se neověřuje.", output)
        self.assertNotIn("Ověřeno", output)

    def test_silence_returns_to_text_without_upload(self):
        sr = self.fake_recognition()
        sr.Recognizer.return_value.listen.side_effect = sr.WaitTimeoutError
        output, ollama, speech = self.run_jarvis(
            ["/hlas", "Ahoj", "/konec"], ["--bez-pameti"], recognition=sr)
        sr.Recognizer.return_value.recognize_google.assert_not_called()
        ollama.chat.assert_called_once()
        speech.init.assert_not_called()
        self.assertIn("vypršel", output)

    def test_google_called_after_microphone_closed(self):
        sr = self.fake_recognition()
        mic = sr.Microphone.return_value
        def transcribe(*args, **kwargs):
            mic.__exit__.assert_called_once()
            return "Ahoj"
        sr.Recognizer.return_value.recognize_google.side_effect = transcribe
        self.run_jarvis(["/hlas", "/konec"], ["--bez-pameti"], recognition=sr)

    def test_online_error_returns_to_text(self):
        sr = self.fake_recognition()
        sr.Recognizer.return_value.recognize_google.side_effect = sr.RequestError
        output, ollama, speech = self.run_jarvis(
            ["/hlas", "Ahoj", "/konec"], ["--bez-pameti"], recognition=sr)
        self.assertIn("Online přepis není dostupný.", output)
        ollama.chat.assert_called_once()
        speech.init.assert_not_called()


if __name__ == "__main__":
    unittest.main()
