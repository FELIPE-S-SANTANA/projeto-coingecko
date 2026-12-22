import os, requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("COINGECKO_API_KEY")

COIN = 'bitcoin'

url = 'https://api.coingecko.com/api/v3/coins/bitcoin/market_chart'

params = {
    "vs_currency": "usd",
    "days": 365
}

# 2. A chave da CoinGecko vai no dicionário de headers
headers = {
    "accept": "application/json",
    "x-cg-demo-api-key": api_key
}

# 3. Faz a requisição passando url, headers e params
try:
    response = requests.get(url, headers=headers, params=params, timeout=10)
    response.raise_for_status()
    
    dados = response.json()
    print(dados)

except requests.exceptions.RequestException as e:
    print(f"Erro na requisição: {e}")