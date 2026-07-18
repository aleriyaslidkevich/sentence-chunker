import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from src.chunker import chunk_text, main, split_sentences


class SplitSentencesTest(unittest.TestCase):
    def test_splits_on_terminal_punctuation(self):
        text = 'One. Two? Three!'
        self.assertEqual(split_sentences(text), ['One.', 'Two?', 'Three!'])

    def test_keeps_closing_bracket_with_sentence(self):
        text = 'Wait (really.) Next.'
        self.assertEqual(split_sentences(text), ['Wait (really.)', 'Next.'])

    def test_returns_empty_list_for_blank_text(self):
        self.assertEqual(split_sentences('   \n\t'), [])


class ChunkTextTest(unittest.TestCase):
    def test_chunks_respect_size_when_possible(self):
        text = 'Alpha beta. Gamma delta. Epsilon zeta. Eta theta.'
        chunks = chunk_text(text, size=30, overlap=0)
        self.assertTrue(all(len(chunk) <= 30 for chunk in chunks))

    def test_overlap_repeats_tail_sentence(self):
        text = 'First sentence. Second sentence. Third sentence.'
        chunks = chunk_text(text, size=40, overlap=16)
        self.assertGreaterEqual(len(chunks), 2)
        self.assertTrue(chunks[1].startswith('Second sentence.'))

    def test_zero_overlap_does_not_repeat(self):
        text = 'First sentence. Second sentence. Third sentence.'
        chunks = chunk_text(text, size=40, overlap=0)
        self.assertEqual(chunks, ['First sentence. Second sentence.', 'Third sentence.'])

    def test_long_sentence_is_kept_whole(self):
        text = 'Short. ' + 'word ' * 20 + 'end.'
        chunks = chunk_text(text, size=20, overlap=0)
        self.assertTrue(any(len(chunk) > 20 for chunk in chunks))

    def test_rejects_zero_size(self):
        with self.assertRaises(ValueError):
            chunk_text('One.', size=0)

    def test_rejects_negative_overlap(self):
        with self.assertRaises(ValueError):
            chunk_text('One.', size=10, overlap=-1)

    def test_rejects_overlap_not_smaller_than_size(self):
        with self.assertRaises(ValueError):
            chunk_text('One.', size=10, overlap=10)


class MainTest(unittest.TestCase):
    def test_main_prints_json_chunks(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'notes.txt'
            path.write_text('One. Two. Three.', encoding='utf-8')
            output = io.StringIO()
            with redirect_stdout(output):
                code = main([str(path), '--size', '12', '--overlap', '0', '--json'])
        self.assertEqual(code, 0)
        payload = json.loads(output.getvalue())
        self.assertEqual(payload[0]['index'], 1)
        self.assertTrue(payload[0]['text'].startswith('One.'))

    def test_main_reports_missing_file(self):
        error = io.StringIO()
        with redirect_stderr(error):
            code = main(['missing.txt'])
        self.assertEqual(code, 2)
        self.assertIn('cannot read', error.getvalue())
