from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from .base import MediaProcessor


class TextProcessor(MediaProcessor):
    """
    Handles sequence-to-sequence abstractive summarization for text files.
    """
    _tokenizer = None
    _model = None

    @classmethod
    def _get_text_components(cls):
        if cls._tokenizer is None or cls._model is None:
            model_name = "sshleifer/distilbart-cnn-12-6"
            cls._tokenizer = AutoTokenizer.from_pretrained(model_name)
            cls._model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        return cls._tokenizer, cls._model

    def process(self) -> dict:
        # Fetching the metadata so it isn't left out of the final payload
        basic_info = self.get_common_metadata()

        try:
            with open(self.file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()

            if not content:
                return {"type": "text", "summary": "Empty text file provided.", **basic_info}

            words = content.split()
            if len(words) < 50:
                return {
                    "type": "text",
                    "summary": content,
                    "note": "Text too short for AI summarization.",
                    **basic_info
                }

            tokenizer, model = self._get_text_components()

            inputs = tokenizer(content, return_tensors="pt", max_length=1024, truncation=True)

            summary_ids = model.generate(
                inputs["input_ids"],
                max_length=130,
                min_length=30,
                length_penalty=2.0,
                num_beams=4,
                early_stopping=True
            )

            summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)

            return {
                "type": "text",
                "summary": summary,
                **basic_info  # Now unpacking the metadata properly
            }

        except Exception as e:
            print(f"TEXT AI ERROR: {str(e)}")
            raise e
