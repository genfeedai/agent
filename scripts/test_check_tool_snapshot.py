"""The drift check passes on a matching revision and fails on an old one."""
import json
from pathlib import Path
import tempfile
import unittest

from check_tool_snapshot import check, write_outputs
from refresh_tools import recorded_revision

RELEASE_SHA = 'a' * 40
OLD_SHA = 'b' * 40


def fake_fetch(url):
    if url.endswith('/releases/latest'):
        return {'tag_name': 'v9.9.9'}
    assert 'sha=v9.9.9' in url and 'path=packages/actions/src' in url
    return [{'sha': RELEASE_SHA}]


class ToolSnapshotDriftTests(unittest.TestCase):
    def root_with_revision(self, revision):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        reference = root / 'skills/genfeed/references'
        reference.mkdir(parents=True)
        (reference / 'tool-catalog.json').write_text(json.dumps({'sourceRevision': revision, 'tools': []}))
        return root

    def test_matching_revision_is_current(self):
        is_current, message, tag = check(fake_fetch, self.root_with_revision(RELEASE_SHA))
        self.assertTrue(is_current)
        self.assertIn('v9.9.9', message)
        self.assertEqual(tag, 'v9.9.9')

    def test_old_revision_is_reported_as_behind(self):
        is_current, message, tag = check(fake_fetch, self.root_with_revision(OLD_SHA))
        self.assertFalse(is_current)
        self.assertIn(OLD_SHA, message)
        self.assertIn(RELEASE_SHA, message)
        self.assertEqual(tag, 'v9.9.9')

    def test_a_release_with_the_same_tools_leaves_the_snapshot_alone(self):
        previous = {'sourceRevision': OLD_SHA, 'tools': [{'name': 'get_ads', 'description': 'Read ads.'}]}
        reworded = [{'name': 'get_ads', 'description': 'Read ads and spend.'}]
        self.assertEqual(recorded_revision(RELEASE_SHA, previous['tools'], previous), OLD_SHA)
        self.assertEqual(recorded_revision(RELEASE_SHA, reworded, previous), RELEASE_SHA)
        self.assertEqual(recorded_revision(RELEASE_SHA, [], {'sourceRevision': None, 'tools': []}), RELEASE_SHA)

    def test_outputs_are_one_line_each(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'output'
            write_outputs('v9.9.9', 'behind', path)
            self.assertEqual(path.read_text(), 'tag=v9.9.9\nmessage=behind\n')


if __name__ == '__main__':
    unittest.main()
