from abc import ABC, abstractmethod
from typing import Any, Dict


class MediaProcessor(ABC):
    """
    Abstract base class defining the contract for all media processors.
    Ensures a uniform interface across different ML processing pipelines.
    """

    def __init__(self, file_path: str):
        self.file_path = file_path

    @abstractmethod
    def process(self) -> Dict[str, Any]:
        """
        Executes the core processing logic for the specific media type.
        Subclasses must implement this to handle their respective ML models.
        """
        pass

    def get_common_metadata(self) -> Dict[str, str]:
        """
        Retrieves foundational metadata shared across all media types.
        """
        return {"file_location": self.file_path}
