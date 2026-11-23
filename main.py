# fisieru asta e mai mult de test, codu care se ocupa de frontend o sa fie intr-un fisier /frontend
# tkinter pt gui?

from backend.APIHandler import APIHandler

api_handler = APIHandler()

if not api_handler.verifica_conectivitate():
    quit() # asta logic o sa treb sa fie inlocuit cand vom face frontendu

lista_proiectii = api_handler.get_proiectii()

print("Filme disponibile:")
for proiectie in lista_proiectii:
    print(f"{proiectie["titlu"]} - Durata: {proiectie["durata"]} minute")

rezervare = api_handler.rezervare_scaun(0, 1, 1)
if not rezervare:
    quit()
if rezervare["id"] == 0:
    print("Scaunul este deja rezervat")
else:
    print(f"Scaunul a fost rezervat cu success! ID: {rezervare["id"]}, rand: {rezervare["rand"]}, numar: {rezervare["numar"]}")

print("Absolute cinema")