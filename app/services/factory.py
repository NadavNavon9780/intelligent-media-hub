from .processors.image import ImageProcessor
from .processors.text import TextProcessor
from .processors.audio import AudioProcessor


class ProcessorFactory:
    @staticmethod
    def get_processor(file_extension: str, file_path: str):
        """
        Factory Method to instantiate the appropriate media processor based on file type.

        Utilizes polymorphism to allow the caller to interact with a generic
        MediaProcessor interface without needing to know the underlying implementation.
        """
        ext = file_extension.lower()
        if ext in ['.jpg', '.jpeg', '.png']:
            return ImageProcessor(file_path)
        elif ext in ['.txt']:
            return TextProcessor(file_path)
        elif ext in ['.wav', '.mp3', '.flac']:
            return AudioProcessor(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
