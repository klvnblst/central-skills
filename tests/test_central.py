import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

path = Path(__file__).resolve().parents[1] / 'scripts' / 'central.py'
spec = importlib.util.spec_from_file_location('central', path)
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


class CentralTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        c.HOME = Path(temp.name).resolve()
        c.LIB = c.HOME / '.agents/skills'
        c.LIB.mkdir(parents=True)
        self.src = c.HOME / 'example'
        self.src.mkdir()
        self.doc = self.src / 'SKILL.md'
        self.doc.write_text('---\nname: example\ndescription: Example skill.\n---\n# Example\n', encoding='utf8')

    def test_standalone_install(self):
        c.publish(self.src, c.publish(self.src))
        c.where('example')
        self.assertEqual(c.inventory(self.src), c.inventory(c.LIB / 'example'))
        with self.assertRaises(ValueError):
            c.publish(self.src)

    def test_changed_content(self):
        digest = c.publish(self.src)
        self.doc.write_text(self.doc.read_text() + 'Changed', encoding='utf8')
        with self.assertRaises(ValueError):
            c.publish(self.src, digest)
        self.assertFalse((c.LIB / 'example').exists())

    def test_sensitive_file(self):
        (self.src / '.env').touch()
        with self.assertRaises(ValueError):
            c.publish(self.src)

    def test_compatibility(self):
        for rel in c.COMPAT:
            (c.HOME / rel).mkdir(parents=True)
        c.publish(self.src, c.publish(self.src))
        for rel in c.COMPAT:
            alias = c.HOME / rel / 'example'
            self.assertTrue(alias.is_junction())
            self.assertTrue((alias / 'SKILL.md').samefile(c.LIB / 'example/SKILL.md'))
            c.unlink(alias, c.LIB / 'example')
        self.assertTrue((c.LIB / 'example/SKILL.md').is_file())

    def test_rollback(self):
        (c.HOME / c.COMPAT[0]).mkdir(parents=True)
        digest = c.publish(self.src)
        with patch.object(c, 'link', side_effect=OSError('Unavailable')):
            with self.assertRaises(OSError):
                c.publish(self.src, digest)
        self.assertFalse((c.LIB / 'example').exists())
        self.assertTrue(self.doc.is_file())


if __name__ == '__main__':
    unittest.main()
