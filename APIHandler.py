# Clasa APIHandler se va ocupa de toate cererile GET si POST ale aplicatiei, si in viitor se va ocupa si de baza de date.

import requests

class APIHandler:
    # todo: ar fi mai bine sa nu fie hardcodat URL-ul
    URL = "http://127.0.0.1:8000" # serverul API ruleaza local la aceasta adresa

    def verifica_conectivitate(self):
        try:
            response = requests.get(self.URL)
            if response.ok:
                return True
            else:
                print(f"API-ul este online dar raspunsul a esuat. Response code: {response.status_code}")
                return False
        except Exception as e:
            print(f"Conexiunea cu API-ul nu a putut fi efectuata. Este pornit serverul? Detalii: {e}.")
            return False

    def get_proiectii(self):
        location = self.URL + "/proiectii"

        try:
            response = requests.get(location)
        except Exception as e:
            print(f"get_proiectii: Conexiunea la API nu a putut fi efectuata: {e}")
            return []

        data = response.json()

        if not response.ok:
            print(f"get_proiectii: Cererea a esuat, status code: {response.status_code}, details: {data["details"]}")

        return data

    def get_scaune_proiectie(self, id_proiectie: int):
        location = self.URL + f"/proiectii/{id_proiectie}/scaune"

        try:
            response = requests.get(location)
        except Exception as e:
            print(f"get_scaune_proiectii: Conexiunea la API nu a putut fi efectuata: {e}")
            return []

        data = response.json()

        if not response.ok:
            print(f"get_scaune_proiectie: Cererea a esuat, status code: {response.status_code}, details: {data["detail"]}")

        return data

    def rezervare_scaun(self, id_proiectie: int, rand: int, numar: int):
        location = self.URL + "/rezervare"
        cerere = {"id_proiectie": id_proiectie, "rand": rand, "numar": numar}

        try:
            response = requests.post(location, json = cerere) # cererea trebuie trimisa ca format json ca sa poata fi interprerata de API
        except Exception as e:
            print(f"rezervare_scaun: Conexiunea la API nu a putut fi efectuata: {e}")
            return []

        data = response.json()

        if not response.ok:
            print(f"rezervare_scaun: Cererea a esuat, status code: {response.status_code}, details: {data["detail"]}")
            return []

        if data["id"] == 0: # scaunul e rezervat deja
            pass

        return data
