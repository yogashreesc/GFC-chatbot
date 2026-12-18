"""Tests for voice input validation."""

import unittest

from voice_input import VoiceInputError, transcribe_audio


class TestVoiceInputValidation(unittest.TestCase):
    def test_empty_audio_is_rejected(self):
        with self.assertRaisesRegex(VoiceInputError, "recording is empty"):
            transcribe_audio(b"")

    def test_invalid_wav_is_rejected(self):
        with self.assertRaisesRegex(VoiceInputError, "valid WAV file"):
            transcribe_audio(b"not a wav file")


if __name__ == "__main__":
    unittest.main(verbosity=2)
