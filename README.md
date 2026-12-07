asta e tot vaibcoat trebuie sa ne uitam prin el

# Rezervari pentru cinematograf P02

## Baza de date si integrarea API

SQLite este inclus in Python (`sqlite3`), nu necesita instalarea unui server SQL.
Baza de date este `backend/cinema.db`, inclusa in proiect si initializata automat la pornirea API-ului. Structura SQL este in `backend/schema.sql`; accesul la baza se face in `backend/database.py`.

### Pornire

Din directorul proiectului, cu `uv` instalat:

```bash
uv sync
uv run fastapi dev
```

In browser: http://127.0.0.1:8000/docs (Swagger, pentru testarea rutelor).
In alt terminal:

```bash
uv run python main.py
```

Fisierul main.py este cel original: afiseaza proiectiile si incearca rezervarea proiectiei 0, randului 1, locului 1. Rezervarea ramane salvata. APIHandler.py este de asemenea neschimbat.

### Tabele

- `sali`: identificator si nume sala.
- `proiectii`: identificator, titlu, durata, sala, data si ora (optional).
- `locuri`: identificator proiectie, rand, numar, pret. Cheie primara compusa (id_proiectie, rand, numar).
- `rezervari`: ID unic, proiectie, rand, numar, nume/email optional, data rezervarii. Constrangerea UNIQUE impiedica rezervarea de doua ori a aceluiasi loc la aceeasi proiectie.
- `configurare`: marcheaza initializarea, pentru a nu suprascrie rezervarile la repornire.

O rezervare existenta determina starea `rezervat=true` a locului; la anulare acesta devine liber. Locul cu aceleasi coordonate dintr-o alta proiectie este independent.

Datele initiale provin din listele placeholder ale proiectului: cele trei titluri si duratele originale, 3 randuri x 4 locuri per proiectie, preturile de 20/25/30/35 si modelul de 5 locuri ocupate copiat separat pentru fiecare proiectie. Rezervarile initiale sunt demonstrative, fara date personale. Deoarece proiectul nu furnizeaza denumiri de sali sau orare reale, s-a folosit `Sala 1`, iar `data_ora` este NULL. Aceste date pot fi modificate cu un editor SQLite. Baza de date nu contine un program real de proiectii.

### Rute API

| Metoda | Ruta | Rol |
| --- | --- | --- |
| GET | `/` | Verificare conectivitate |
| GET | `/proiectii` | Lista proiectiilor |
| GET | `/proiectii/0` | Detalii proiectie |
| GET | `/proiectii/0/scaune` | Toate locurile |
| GET | `/proiectii/0/scaune?rand=1` | Locurile randului 1 |
| GET | `/proiectii/0/scaune?rand=1&numar=1` | Un loc |
| POST | `/rezervare` | Rezerva un loc |
| GET | `/rezervare/16` | Cauta rezervarea dupa ID (exemplu) |
| DELETE | `/rezervare/16` | Anuleaza rezervarea dupa ID (exemplu) |

Exemplu POST:

```json
{"id_proiectie": 0, "rand": 1, "numar": 1}
```

Optional: campurile `nume` si `email`. ID-ul 0 in raspuns indica un loc deja ocupat, conform contractului API initial. Datele invalide (proiectie sau loc inexistent) produc HTTP 404. Endpointurile de cautare si anulare sunt destinate prototipului local; autentificarea/autorizarea, administrarea prin API, rezervarile multiple intr-o singura cerere si GUI-ul nu sunt implementate aici.

### Teste

```bash
uv run python -m unittest discover -s tests -v
```

Testele folosesc o baza temporara, nu modifica `cinema.db`. Verifica initializarea, independenta locurilor, persistenta la repornire, anularea, validarea si rezervarile simultane. Pentru o baza alternativa se poate seta variabila de mediu `CINEMA_DB_PATH`.
