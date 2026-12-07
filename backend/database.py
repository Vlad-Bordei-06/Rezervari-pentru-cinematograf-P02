"""Accesul la baza de date SQLite, separat de rutele HTTP."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DIRECTOR = Path(__file__).resolve().parent
DB_PATH = DIRECTOR / "cinema.db"


@contextmanager
def conectare():
    cale = Path(os.environ.get("CINEMA_DB_PATH", DB_PATH))
    cale.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(cale, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def initializeaza_db():
    with conectare() as conn:
        conn.executescript((DIRECTOR / "schema.sql").read_text(encoding="utf-8"))
        # Seed o singura data. Repornirea nu recreeaza rezervarile anulate.
        conn.execute("BEGIN IMMEDIATE")
        if conn.execute("SELECT 1 FROM configurare WHERE cheie = 'seed_initial'").fetchone():
            return
        conn.execute("INSERT INTO sali (id, nume) VALUES (1, 'Sala 1')")
        filme_initiale = [
            {"titlu": "omul paianjen calea catre casa", "durata": 1234},
            {"titlu": "darth vlader", "durata": 5678},
            {"titlu": "abcdefghi", "durata": 67676767}
        ]

        scaune_initiale = [
            [], # randu 0 (unused)
            [ # randu 1
                {},
                {"pret": 20, "rezervat": False},
                {"pret": 25, "rezervat": False},
                {"pret": 30, "rezervat": True},
                {"pret": 35, "rezervat": True},
            ],
            [ # randu 2
                {},
                {"pret": 20, "rezervat": False},
                {"pret": 25, "rezervat": False},
                {"pret": 30, "rezervat": False},
                {"pret": 35, "rezervat": False},
            ],
            [ # randu 3
                {},
                {"pret": 20, "rezervat": True},
                {"pret": 25, "rezervat": True},
                {"pret": 30, "rezervat": True},
                {"pret": 35, "rezervat": False},
            ]
        ]
        for id_proiectie, film in enumerate(filme_initiale):
            conn.execute("INSERT INTO proiectii (id, titlu, durata, id_sala) VALUES (?, ?, ?, 1)",
                         (id_proiectie, film["titlu"], film["durata"]))
            for rand, scaune in enumerate(scaune_initiale):
                for numar, scaun in enumerate(scaune):
                    if not scaun:
                        continue
                    conn.execute("INSERT INTO locuri VALUES (?, ?, ?, ?)",
                                 (id_proiectie, rand, numar, scaun["pret"]))
                    if scaun["rezervat"]:
                        conn.execute("INSERT INTO rezervari (id_proiectie, rand, numar) VALUES (?, ?, ?)",
                                     (id_proiectie, rand, numar))
        conn.execute("INSERT INTO configurare VALUES ('seed_initial', '1')")


def lista_proiectii(conn):
    return [dict(row) for row in conn.execute("""
        SELECT p.id, p.titlu, p.durata, p.id_sala, s.nume AS sala, p.data_ora
        FROM proiectii p JOIN sali s ON s.id = p.id_sala ORDER BY p.id
    """)]


def cauta_proiectie(conn, id_proiectie):
    row = conn.execute("""
        SELECT p.id, p.titlu, p.durata, p.id_sala, s.nume AS sala, p.data_ora
        FROM proiectii p JOIN sali s ON s.id = p.id_sala WHERE p.id = ?
    """, (id_proiectie,)).fetchone()
    return dict(row) if row else None


def lista_locuri(conn, id_proiectie):
    return conn.execute("""
        SELECT l.rand, l.numar, l.pret, (r.id IS NOT NULL) AS rezervat
        FROM locuri l LEFT JOIN rezervari r
          ON r.id_proiectie = l.id_proiectie AND r.rand = l.rand AND r.numar = l.numar
        WHERE l.id_proiectie = ? ORDER BY l.rand, l.numar
    """, (id_proiectie,)).fetchall()


def adauga_rezervare(conn, id_proiectie, rand, numar, nume=None, email=None):
    cursor = conn.execute("""
        INSERT INTO rezervari (id_proiectie, rand, numar, nume, email)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT (id_proiectie, rand, numar) DO NOTHING
    """, (id_proiectie, rand, numar, nume, email))
    return cursor.lastrowid if cursor.rowcount == 1 else 0


def cauta_rezervare(conn, id_rezervare):
    row = conn.execute("""
        SELECT r.id, r.id_proiectie AS proiectie, r.rand, r.numar, r.nume,
               r.email, r.data_rezervare, p.titlu, l.pret
        FROM rezervari r JOIN proiectii p ON p.id = r.id_proiectie
        JOIN locuri l ON l.id_proiectie = r.id_proiectie AND l.rand = r.rand AND l.numar = r.numar
        WHERE r.id = ?
    """, (id_rezervare,)).fetchone()
    return dict(row) if row else None


def scaune_proiectie(conn, id_proiectie):
    locuri = lista_locuri(conn, id_proiectie)
    scaune = [[] for _ in range(max((l["rand"] for l in locuri), default=0) + 1)]
    for loc in locuri:
        rand, numar = loc["rand"], loc["numar"]
        while len(scaune[rand]) <= numar:
            scaune[rand].append({})
        scaune[rand][numar] = {"pret": loc["pret"], "rezervat": bool(loc["rezervat"])}
    return scaune
