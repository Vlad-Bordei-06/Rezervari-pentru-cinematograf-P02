# API-ul ar trebui sa faca conexiunea intre frontend (utilizator) si baza de date:
# verifica cererile si citeste din/modifica baza de date pe baza acestuia

# Ce ar trebui sa poata sa faca API-ul:
# GET/SET proiectiile disponibile (SET-ul poate nu? vedem)
# GET lista de scaune a unei proiectii
# GET/SET rezervarea unui scaun dintr-o proiectie, in urma verificarilor desigur
# poate altele

# Ca sa pornesti aplicatia: uv run fastapi dev (desigur uv trebuie sa fie instalat)

from fastapi import FastAPI, HTTPException  # Folosim FastAPI pentru administrarea API-ului
from pydantic import BaseModel  # Folosim Pydantic pentru modelele de date necesare pentru request body

from contextlib import asynccontextmanager
from backend import database as db

# lista asta trebuie eventual inlocuita cu intrarile dintr-o baza de date
# la fel, inlocuit de o baza de date
# scaune[2][3] = scaunul de pe randul 2 cu numarul 3

class CerereRezervare(BaseModel): # baza cererii de rezervare trimise catre API
    id_proiectie: int
    rand: int
    numar: int
    nume: str | None = None
    email: str | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.initializeaza_db()
    yield


app = FastAPI(lifespan=lifespan)

@app.get("/")
def root():  # todo: afla ce inseamna keywordu 'async'
    return {"message": "Hello World"}

@app.get("/proiectii")
def get_lista_proiectii():
    with db.conectare() as conn:
        return db.lista_proiectii(conn)

@app.get("/proiectii/{id_proiectie}")
def get_proiectie(id_proiectie: int):
    with db.conectare() as conn:
        info = db.cauta_proiectie(conn, id_proiectie)
    if info is None:
        raise HTTPException(status_code = 404, detail = "Proiectia nu exista")
    info.pop("id")
    return {"id": id_proiectie, "info": info}

@app.get("/proiectii/{id_proiectie}/scaune")
def get_scaune_proiectie(id_proiectie: int, rand: int = 0, numar: int = 0):
    with db.conectare() as conn:
        if db.cauta_proiectie(conn, id_proiectie) is None:
            raise HTTPException(status_code = 404, detail = "Proiectia nu exista")
        lista_scaune = db.scaune_proiectie(conn, id_proiectie)
    if rand < 0 or rand >= len(lista_scaune):
        raise HTTPException(status_code = 404, detail = "Randul nu exista")
    if rand == 0 and numar != 0:
        raise HTTPException(status_code = 404, detail = "Scaunul nu exista")
    if rand != 0 and (numar < 0 or numar >= len(lista_scaune[rand])):
        raise HTTPException(status_code = 404, detail = "Scaunul nu exista")

    if rand == 0: # returneaza toate scaunele dintr-o sala/proiectie
        return {"id": id_proiectie, "scaune": lista_scaune}
    if numar == 0: # returneaza toate scaunele de pe un rand anume
        return {"id": id_proiectie, "rand": rand, "scaune": lista_scaune[rand]}

    # returneaza un scaun anume
    return {"id": id_proiectie, "rand": rand, "numar": numar, "scaun": lista_scaune[rand][numar]}

@app.post("/rezervare")
def initiaza_rezervare(cerere_rezervare: CerereRezervare):
    rezervare = {"id": 0, "proiectie": "", "rand": 0, "numar": 0}

    with db.conectare() as conn:
        if db.cauta_proiectie(conn, cerere_rezervare.id_proiectie) is None:
            raise HTTPException(status_code = 404, detail = "Proiectia nu exista")
        scaun = conn.execute("SELECT 1 FROM locuri WHERE id_proiectie = ? AND rand = ? AND numar = ?",
                             (cerere_rezervare.id_proiectie, cerere_rezervare.rand, cerere_rezervare.numar)).fetchone()
        if scaun is None:
            raise HTTPException(status_code = 404, detail = "Scaunul nu exista")
        id_rezervare = db.adauga_rezervare(conn, cerere_rezervare.id_proiectie, cerere_rezervare.rand, cerere_rezervare.numar, cerere_rezervare.nume, cerere_rezervare.email)

    if id_rezervare == 0: # daca scaunul este rezervat, returneaza o rezervare cu ID-ul 0 (rezervare esuata)
        return rezervare

    # todo: cand baza de date e gata, stocheaza rezervarile in baza de date
    rezervare.update(id = id_rezervare, proiectie = cerere_rezervare.id_proiectie, rand = cerere_rezervare.rand, numar = cerere_rezervare.numar)

    return rezervare


@app.get("/rezervare/{id_rezervare}")
def get_rezervare(id_rezervare: int):
    with db.conectare() as conn:
        rezervare = db.cauta_rezervare(conn, id_rezervare)
        if rezervare is None:
            raise HTTPException(status_code=404, detail="Rezervarea nu exista")
        return rezervare


@app.delete("/rezervare/{id_rezervare}")
def anuleaza_rezervare(id_rezervare: int):
    with db.conectare() as conn:
        cursor = conn.execute("DELETE FROM rezervari WHERE id = ?", (id_rezervare,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Rezervarea nu exista")
        return {"id": id_rezervare, "anulata": True}
