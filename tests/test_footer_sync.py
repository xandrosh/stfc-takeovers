import unittest
import tempfile
import os

import main


class TestFooterSync(unittest.TestCase):
    def test_footer_matches_map(self):
        # write to a temporary file and verify contents match NOTE_EMOJI_MAP
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, 'footer.txt')
            main.write_footer_from_map(path)

            with open(path, 'r') as fh:
                content = fh.read().splitlines()

            # The generator now emits lines like: {emoji} = KEY | english / spanish
            expected = []
            for key, emoji in main.NOTE_EMOJI_MAP.items():
                # recreate the description map used by the generator
                desc_map = {
                    'NO RISK': 'no risk / sin riesgo',
                    'LOW RISK': 'low risk / riesgo bajo',
                    'MEDIUM RISK': 'medium risk / riesgo medio',
                    'HIGH RISK': 'high risk / riesgo alto',
                    'DEFINITE DANGER': 'definite danger / peligro definido',
                    'DEFENSE': 'defense / defensa',
                    'CAPTURE': 'capture / lucha para capturar',
                    'PASSING': 'passing territory / pasar territorio'
                }
                desc = desc_map.get(key, key)
                expected.append(f"{emoji} = {key} | {desc}")

            # Compare as sets to avoid ordering issues
            self.assertEqual(set(content), set(expected))


if __name__ == '__main__':
    unittest.main()
