"""Fișierele frontendului: cache lung pentru assets/, comprimare când există .gz."""
import gzip
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ['DATABASE_URL'] = os.environ.get('TEST_DATABASE_URL', 'sqlite://')
os.environ['SECRET_KEY'] = 'isolated-static-test-key'
os.environ['RATELIMIT_ENABLED'] = '0'
os.environ['FLASK_DEBUG'] = '0'

from app import create_app


class StaticFilesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        dist = Path(self.tmp.name)
        (dist / 'assets').mkdir()
        self.js = 'console.log("salut");' * 200
        (dist / 'index.html').write_text('<!doctype html><title>x</title>')
        (dist / 'assets' / 'index-abc123.js').write_text(self.js)
        (dist / 'assets' / 'index-abc123.js.gz').write_bytes(gzip.compress(self.js.encode()))
        (dist / 'assets' / 'door-abc123.webp').write_bytes(b'RIFF....WEBP')
        patcher = patch('app.routes.FRONTEND_DIST', str(dist))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.tmp.cleanup)
        self.client = self.app.test_client()

    def test_assets_are_cached_for_a_year(self):
        for path in ('/assets/index-abc123.js', '/assets/door-abc123.webp'):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            self.assertIn('max-age=31536000', response.headers['Cache-Control'], path)
            self.assertIn('immutable', response.headers['Cache-Control'], path)

    def test_index_is_always_revalidated(self):
        for path in ('/', '/dirty-santa/ABC234', '/advent'):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)
            self.assertNotIn('immutable', response.headers.get('Cache-Control', ''), path)
            self.assertIn('<title>x</title>', response.get_data(as_text=True), path)

    def test_gzip_only_when_accepted(self):
        zipped = self.client.get('/assets/index-abc123.js', headers={'Accept-Encoding': 'gzip, deflate, br'})
        self.assertEqual(zipped.headers['Content-Encoding'], 'gzip')
        self.assertEqual(zipped.mimetype, 'text/javascript')
        self.assertEqual(gzip.decompress(zipped.data).decode(), self.js)
        self.assertIn('Accept-Encoding', zipped.headers['Vary'])

        plain = self.client.get('/assets/index-abc123.js')
        self.assertNotIn('Content-Encoding', plain.headers)
        self.assertEqual(plain.get_data(as_text=True), self.js)

    def test_no_path_tricks(self):
        # Cu „..” nu se ajunge la codul serverului: primești pagina aplicației (index.html).
        for path in ('/assets/../../app/routes.py', '/assets/%2e%2e/%2e%2e/app/routes.py', '/..%2fapp%2froutes.py'):
            body = self.client.get(path).get_data(as_text=True)
            self.assertNotIn('send_from_directory', body, path)
        self.assertEqual(self.client.get('/api/nu-exista').status_code, 404)


if __name__ == '__main__':
    unittest.main()
