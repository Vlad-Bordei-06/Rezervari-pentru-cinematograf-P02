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

# lista asta trebuie eventual inlocuita cu intrarile dintr-o baza de date
lista_filme_placeholder = [
    {"titlu": "omul paianjen calea catre casa", "durata": 1234},
    {"titlu": "darth vlader", "durata": 5678},
    {"titlu": "abcdefghi", "durata": 67676767}
]

# la fel, inlocuit de o baza de date
# scaune[2][3] = scaunul de pe randul 2 cu numarul 3
lista_scaune_placeholder = [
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

class CerereRezervare(BaseModel): # baza cererii de rezervare trimise catre API
    id_proiectie: int
    rand: int
    numar: int


app = FastAPI()

@app.get("/")
def root():  # todo: afla ce inseamna keywordu 'async'
    return {"message": "Hello World"}

@app.get("/proiectii")
def get_lista_proiectii():
    return lista_filme_placeholder

@app.get("/proiectii/{id_proiectie}")
def get_proiectie(id_proiectie: int):
    if id_proiectie >= len(lista_filme_placeholder) or id_proiectie < 0:
        raise HTTPException(status_code = 404, detail = "Proiectia nu exista")
    return {"id": id_proiectie, "info": lista_filme_placeholder[id_proiectie]}

@app.get("/proiectii/{id_proiectie}/scaune")
def get_scaune_proiectie(id_proiectie: int, rand: int = 0, numar: int = 0):
    if id_proiectie >= len(lista_filme_placeholder) or id_proiectie < 0:
        raise HTTPException(status_code = 404, detail = "Proiectia nu exista")
    if rand < 0 or rand >= len(lista_scaune_placeholder):
        raise HTTPException(status_code = 404, detail = "Randul nu exista")
    if rand != 0 and (numar < 0 or numar >= len(lista_scaune_placeholder[rand])):
        raise HTTPException(status_code = 404, detail = "Scaunul nu exista")

    if rand == 0: # returneaza toate scaunele dintr-o sala/proiectie
        return {"id": id_proiectie, "scaune": lista_scaune_placeholder}
    if numar == 0: # returneaza toate scaunele de pe un rand anume
        return {"id": id_proiectie, "rand": rand, "scaune": lista_scaune_placeholder[rand]}

    # returneaza un scaun anume
    return {"id": id_proiectie, "rand": rand, "numar": numar, "scaun": lista_scaune_placeholder[rand][numar]}

@app.post("/rezervare")
def initiaza_rezervare(cerere_rezervare: CerereRezervare):
    rezervare = {"id": 0, "proiectie": "", "rand": 0, "numar": 0}

    scaun = lista_scaune_placeholder[cerere_rezervare.rand][cerere_rezervare.numar]

    if scaun["rezervat"] is True: # daca scaunul este rezervat, returneaza o rezervare cu ID-ul 0 (rezervare esuata)
        return rezervare

    lista_scaune_placeholder[cerere_rezervare.rand][cerere_rezervare.numar]["rezervat"] = True

    # todo: cand baza de date e gata, stocheaza rezervarile in baza de date
    rezervare.update(id = 1, proiectie = cerere_rezervare.id_proiectie, rand = cerere_rezervare.rand, numar = cerere_rezervare.numar)

    return rezervare
