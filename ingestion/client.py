import os
import time
import requests

BASE_URL = "https://api.coingecko.com/api/v3"

MAX_RETRIES = 5
tentativas_ultima_chamada = 0


def get_headers():
    api_key = os.getenv("COINGECKO_API_KEY")
    if not api_key:
        raise ValueError("COINGECKO_API_KEY não encontrada. Verifique o .env")
    return {
        "accept": "application/json",
        "x-cg-demo-api-key": api_key,
    }



def _get(path, params):
    global tentativas_ultima_chamada
    url = f"{BASE_URL}{path}"
    for tentativa in range(1, MAX_RETRIES + 1):
        tentativas_ultima_chamada = tentativa
        response = requests.get(url, headers=get_headers(), params=params, timeout=10)

        if response.status_code == 429 or response.status_code >= 500:
            if tentativa == MAX_RETRIES:
                break
            espera = int(response.headers.get("Retry-After", 2 ** tentativa))
            print(f"HTTP {response.status_code}, tentativa {tentativa}/{MAX_RETRIES}, aguardando {espera}s")
            time.sleep(espera)
            continue

        response.raise_for_status()
        return response.json()

    raise RuntimeError(f"Falhou após {MAX_RETRIES} tentativas em {path}")


def fetch_markets(vs_currency="usd", per_page=250, page=1):
    params = {
        "vs_currency": vs_currency,
        "per_page": per_page,
        "page": page,
    }
    return _get("/coins/markets", params)