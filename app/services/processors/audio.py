from transformers import pipeline
from .base import MediaProcessor


class AudioProcessor(MediaProcessor):
    """
    Handles automatic speech recognition (ASR) for audio files.
    """
    # Class-level variable to cache the model in memory
    _transcriber = None

    @classmethod
    def _get_transcriber(cls):
        """Lazy-loads the model only on the first request."""
        if cls._transcriber is None:
            cls._transcriber = pipeline("automatic-speech-recognition", model="openai/whisper-tiny")
        return cls._transcriber

    def process(self) -> dict:
        basic_info = self.get_common_metadata()

        transcriber = self._get_transcriber()

        result = transcriber(self.file_path)

        return {
            "type": "audio",
            "summary": result["text"],
            **basic_info
        }
