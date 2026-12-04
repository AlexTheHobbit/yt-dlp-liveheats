"""Tests for the LiveHeats plugin. Run from the repo root: python -m pytest tests

Set LIVEHEATS_SKIP_NETWORK=1 to run only the offline URL-matching tests.
"""
import importlib.util
import os
import unittest

from yt_dlp import YoutubeDL

# Load this repo's file directly, so an installed copy of the plugin can't shadow it
_PATH = os.path.join(os.path.dirname(__file__), '..', 'yt_dlp_plugins', 'extractor', 'liveheats.py')
_spec = importlib.util.spec_from_file_location('liveheats_under_test', _PATH)
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
LiveHeatsIE = _module.LiveHeatsIE


class TestURLMatching(unittest.TestCase):
    def test_matches(self):
        for test in LiveHeatsIE._TESTS:
            self.assertTrue(LiveHeatsIE.suitable(test['url']), test['url'])

    def test_heat_id(self):
        url = 'https://liveheats.com/events/1/schedule?watch=replay&heatId=42&replayId=7'
        self.assertEqual(LiveHeatsIE._match_id(url), '42')

    def test_rejects_non_heat_links(self):
        for url in (
            'https://liveheats.com/events/466238/schedule',
            'https://liveheats.com/surfingaus',
            'https://example.com/?heatId=1',
        ):
            self.assertFalse(LiveHeatsIE.suitable(url), url)


@unittest.skipIf(os.environ.get('LIVEHEATS_SKIP_NETWORK'), 'network tests disabled')
class TestExtraction(unittest.TestCase):
    def test_info_dict(self):
        test = LiveHeatsIE._TESTS[0]
        with YoutubeDL({'quiet': True, 'skip_download': True}) as ydl:
            ydl.add_info_extractor(LiveHeatsIE())
            info = ydl.extract_info(test['url'], download=False, ie_key='LiveHeats')
        for key, expected in test['info_dict'].items():
            self.assertEqual(info.get(key), expected, key)
        heights = {f.get('height') for f in info['formats']}
        self.assertGreater(len(heights), 1, 'expected several qualities')


if __name__ == '__main__':
    unittest.main()
