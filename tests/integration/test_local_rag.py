import unittest
from unittest.mock import patch

from app.baseline.dense import Dense, CONFIG, chunks
from app.baseline.encoder import Encoder
from app.baseline.generation import Generator


class LocalRag(unittest.TestCase):
    def test_offline(self):
        index = Dense()
        self.assertEqual(list(index.items.values()), list(chunks(index.encoder)))
        for item in index.items.values():
            self.assertLessEqual(index.encoder.count(item["text"]), CONFIG["max_tokens"])
            self.assertEqual(item["metadata"]["tokens"], index.encoder.count(item["text"]))
        with self.assertRaises(ValueError):
            index.search("policy " * 255)
        self.assertEqual(index.encoder.count("policy " * 254), 256)
        self.assertTrue(index.encoder.encode(["policy " * 254]).shape == (1,384))
        with patch.object(Encoder, "encode", side_effect=AssertionError("unexpected rebuild")):
            self.assertEqual(Dense().new_vectors, 0)
        question = "What should I do about a lost company laptop?"
        hits = index.search(question)
        self.assertEqual(len(hits), 5)
        self.assertEqual([h["similarity"] for h in hits],
                         sorted([h["similarity"] for h in hits], reverse=True))
        generator = Generator(index.key)
        with patch.object(generator, "authorize", return_value="mock"), patch.object(
                generator, "request", return_value=(
                    dict(status="answer",answer="Mock response",citations=[1]), 10, 3)):
            output = generator.answer(question, hits)
        self.assertEqual(output["citations"][0]["chunk_id"], hits[0]["id"])
