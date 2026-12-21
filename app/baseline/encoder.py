"""Offline CPU encoder. Reject truncation before every call."""
import os

from scripts.prepare_encoder import FOLDER, WEIGHTS, digest

os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1",
                  TOKENIZERS_PARALLELISM="false", ANONYMIZED_TELEMETRY="False")


class Encoder:
    def __init__(self):
        import torch
        from sentence_transformers import SentenceTransformer

        if digest(FOLDER / "model.safetensors") != WEIGHTS:
            raise ValueError("Unexpected weights")
        torch.set_num_threads(2)
        self.model = SentenceTransformer(str(FOLDER), device="cpu", local_files_only=True,
                                         trust_remote_code=False)
        self.tokenizer = self.model.tokenizer
        self.limit = min(self.model.max_seq_length, self.tokenizer.model_max_length)
        if self.limit != 256 or self.model.get_sentence_embedding_dimension() != 384:
            raise ValueError("Unexpected encoder profile")

    def count(self, text):
        return len(self.tokenizer.encode(text, add_special_tokens=True, truncation=False))

    def encode(self, texts):
        if not texts or any(not t.strip() or self.count(t) > self.limit for t in texts):
            raise ValueError("Empty or oversized encoder input")
        return self.model.encode(texts, batch_size=16, normalize_embeddings=True,
                                 show_progress_bar=False, convert_to_numpy=True)
