import unittest

import main


class TestNoteEmojiMapping(unittest.TestCase):
    def test_canonical_mappings(self):
        # all keys in NOTE_EMOJI_MAP should map (case-insensitive) to their emoji
        for key, emoji in main.NOTE_EMOJI_MAP.items():
            # key may be uppercase in the mapping; test lowercase and mixed case inputs
            self.assertEqual(main.map_note_to_emoji(key), emoji)
            self.assertEqual(main.map_note_to_emoji(key.lower()), emoji)
            self.assertEqual(main.map_note_to_emoji(key.title()), emoji)

    def test_emoji_shortcode_passthrough(self):
        # If the note already contains ':' assume it's an emoji shortcode and return unchanged
        self.assertEqual(main.map_note_to_emoji(':shield:'), ':shield:')
        self.assertEqual(main.map_note_to_emoji(':fire:'), ':fire:')

    def test_unknown_note_returns_literal(self):
        # Unknown notes (without ':') should be returned verbatim
        self.assertEqual(main.map_note_to_emoji('SOMETHING_UNKNOWN'), 'SOMETHING_UNKNOWN')

    def test_empty_or_none(self):
        self.assertEqual(main.map_note_to_emoji(''), '')
        self.assertEqual(main.map_note_to_emoji(None), '')


if __name__ == '__main__':
    unittest.main()
