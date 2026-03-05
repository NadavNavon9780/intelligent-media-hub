import pytest
from app.services.factory import ProcessorFactory
from app.services.processors.image import ImageProcessor
from app.services.processors.text import TextProcessor
from app.services.processors.audio import AudioProcessor


def test_factory_returns_image_processor():
    # Arrange & Act
    processor = ProcessorFactory.get_processor(".jpg", "dummy/path.jpg")
    # Assert
    assert isinstance(processor, ImageProcessor)


def test_factory_returns_text_processor():
    processor = ProcessorFactory.get_processor(".txt", "dummy/path.txt")
    assert isinstance(processor, TextProcessor)


def test_factory_returns_audio_processor():
    processor = ProcessorFactory.get_processor(".wav", "dummy/path.wav")
    assert isinstance(processor, AudioProcessor)


def test_factory_raises_value_error_for_invalid_extension():
    # CS Concept: Exception Testing
    # We use a Context Manager to verify that a specific error is thrown.
    with pytest.raises(ValueError) as exc_info:
        ProcessorFactory.get_processor(".exe", "dummy/path.exe")

    assert "Unsupported file type: .exe" in str(exc_info.value)