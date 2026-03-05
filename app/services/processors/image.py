from PIL import Image
from transformers import CLIPProcessor, CLIPModel
from .base import MediaProcessor


class ImageProcessor(MediaProcessor):
    """
    Handles zero-shot image classification to detect primary subjects within an image.
    """
    _model = None
    _processor = None

    @classmethod
    def _get_clip_components(cls):
        if cls._model is None or cls._processor is None:
            cls._model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
            cls._processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")
        return cls._model, cls._processor

    def process(self) -> dict:
        basic_info = self.get_common_metadata()

        image = Image.open(self.file_path)
        model, processor = self._get_clip_components()

        candidate_labels = [
            # Animals & People
            "a cat",
            "a dog",
            "a bird",
            "wildlife or an animal",
            "a single person",
            "a crowd of people",

            # Nature & Environments
            "a natural landscape",
            "a sandy beach or desert",
            "a snowy environment",
            "a dense forest",
            "a mountain range",
            "the ocean or a body of water",

            # Urban & Man-Made
            "a city skyline",
            "a building or architecture",
            "a car",
            "an airplane or large vehicle",
            "an indoor room or office",
            "a street or road",

            # Common Objects & Miscellaneous
            "a plate of food or a meal",
            "a document with text",
            "a piece of art or an illustration",
            "a screenshot or digital computer graphic"
        ]

        inputs = processor(text=candidate_labels, images=image, return_tensors="pt", padding=True)
        outputs = model(**inputs)

        probs = outputs.logits_per_image.softmax(dim=1)
        best_label_idx = probs.argmax().item()
        detected_tag = candidate_labels[best_label_idx]

        results = {
            "type": "image",
            "detected_label": detected_tag,
            "confidence_score": float(probs[0][best_label_idx]),
            "resolution": f"{image.width}x{image.height}",
            **basic_info
        }

        return results
