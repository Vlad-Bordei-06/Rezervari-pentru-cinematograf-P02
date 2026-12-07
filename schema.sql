PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS sali (
    id INTEGER PRIMARY KEY,
    nume TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS proiectii (
    id INTEGER PRIMARY KEY,
    titlu TEXT NOT NULL,
    durata INTEGER NOT NULL CHECK (durata > 0),
    id_sala INTEGER NOT NULL REFERENCES sali(id),
    data_ora TEXT
);

-- Fiecare proiectie are propria configuratie de locuri si preturi.
CREATE TABLE IF NOT EXISTS locuri (
    id_proiectie INTEGER NOT NULL REFERENCES proiectii(id) ON DELETE CASCADE,
    rand INTEGER NOT NULL CHECK (rand > 0),
    numar INTEGER NOT NULL CHECK (numar > 0),
    pret INTEGER NOT NULL CHECK (pret >= 0),
    PRIMARY KEY (id_proiectie, rand, numar)
);

-- Un loc este ocupat daca exista o rezervare pentru el.
CREATE TABLE IF NOT EXISTS rezervari (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_proiectie INTEGER NOT NULL,
    rand INTEGER NOT NULL,
    numar INTEGER NOT NULL,
    nume TEXT,
    email TEXT,
    data_rezervare TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
    UNIQUE (id_proiectie, rand, numar),
    FOREIGN KEY (id_proiectie, rand, numar)
        REFERENCES locuri(id_proiectie, rand, numar) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS configurare (
    cheie TEXT PRIMARY KEY,
    valoare TEXT NOT NULL
);
