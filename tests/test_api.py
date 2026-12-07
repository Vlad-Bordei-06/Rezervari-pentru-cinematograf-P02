import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from backend.api import app
from backend.database import conectare


class TestCinema(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.env = patch.dict(os.environ, {"CINEMA_DB_PATH": str(Path(self.temp.name) / "test.db")})
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_persistenta_si_independenta(self):
        with TestClient(app) as c:
            self.assertEqual(len(c.get('/proiectii').json()), 3)
            self.assertEqual(c.get('/proiectii/0').json()['info']['sala'], 'Sala 1')
            for i in range(3):
                s = c.get(f'/proiectii/{i}/scaune').json()['scaune']
                self.assertEqual(sum(len(r)-1 for r in s[1:]), 12)
                self.assertFalse(s[1][1]['rezervat'])
                self.assertTrue(s[1][3]['rezervat'])
            payload = dict(id_proiectie=0, rand=1, numar=1, nume='Test')
            r = c.post('/rezervare', json=payload).json()
            self.assertGreater(r['id'], 0)
            self.assertEqual(c.post('/rezervare', json=payload).json()['id'], 0)
            self.assertFalse(c.get('/proiectii/1/scaune?rand=1&numar=1').json()['scaun']['rezervat'])
            r2 = c.post('/rezervare', json={**payload, 'id_proiectie': 1}).json()
            self.assertNotEqual(r2['id'], r['id'])
        with TestClient(app) as c:
            self.assertTrue(c.get('/proiectii/0/scaune?rand=1&numar=1').json()['scaun']['rezervat'])
            self.assertEqual(c.get(f"/rezervare/{r['id']}").json()['nume'], 'Test')
            self.assertEqual(c.delete(f"/rezervare/{r['id']}").status_code, 200)
        with TestClient(app) as c:
            self.assertFalse(c.get('/proiectii/0/scaune?rand=1&numar=1').json()['scaun']['rezervat'])
            self.assertTrue(c.get('/proiectii/1/scaune?rand=1&numar=1').json()['scaun']['rezervat'])

    def test_validare(self):
        with TestClient(app) as c:
            for p, r, n in [(99, 1, 1), (-1, 1, 1), (0, 0, 1), (0, 1, 0), (0, 4, 1), (0, 1, 5)]:
                self.assertEqual(c.post('/rezervare', json=dict(id_proiectie=p, rand=r, numar=n)).status_code, 404)
            self.assertEqual(c.get('/proiectii/0/scaune?rand=0&numar=1').status_code, 404)
            self.assertEqual(c.delete('/rezervare/999').status_code, 404)

    def test_rezervari_simultane(self):
        with TestClient(app) as c:
            def rezerva(_):
                return c.post('/rezervare', json=dict(id_proiectie=0, rand=2, numar=1)).json()['id']
            with ThreadPoolExecutor(max_workers=8) as pool:
                ids = list(pool.map(rezerva, range(8)))
            self.assertEqual(sum(i > 0 for i in ids), 1)
            with conectare() as conn:
                self.assertEqual(conn.execute('PRAGMA integrity_check').fetchone()[0], 'ok')


if __name__ == '__main__':
    unittest.main()
