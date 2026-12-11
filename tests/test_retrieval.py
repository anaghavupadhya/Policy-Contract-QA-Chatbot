import unittest
from retrieval import split_text, retrieve, tokenize


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.chunks = [
            {"text": "Employees receive 18 annual leave days each year.", "file": "policy.pdf", "page": 1},
            {"text": "Travel expense claims must be submitted within 15 calendar days.", "file": "travel.pdf", "page": 2},
        ]

    def test_tokenize_removes_common_words(self):
        self.assertEqual(tokenize("What is the annual leave policy?"), ["annual", "leave", "policy"])

    def test_split_text_creates_overlapping_chunks(self):
        chunks = split_text("one two three four five six", chunk_size=4, overlap=2)
        self.assertEqual(chunks, ["one two three four", "three four five six"])

    def test_retrieve_finds_relevant_chunk(self):
        results = retrieve("How many annual leave days?", self.chunks)
        self.assertGreaterEqual(len(results), 1)
        self.assertEqual(results[0][1]["file"], "policy.pdf")

    def test_retrieve_returns_empty_for_unrelated_question(self):
        self.assertEqual(retrieve("What is the office parking policy?", self.chunks), [])

    def test_retrieve_preserves_source_page(self):
        results = retrieve("travel expense claims deadline", self.chunks)
        self.assertEqual(results[0][1]["page"], 2)

    def test_split_text_rejects_invalid_overlap(self):
        with self.assertRaises(ValueError):
            split_text("some words", chunk_size=4, overlap=4)


if __name__ == "__main__":
    unittest.main()
