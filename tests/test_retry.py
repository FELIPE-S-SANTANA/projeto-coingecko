import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ingestion"))

import client


class FakeResponse:
    def __init__(self, status_code, payload=None, headers=None):
        self.status_code = status_code
        self._payload = payload
        self.headers = headers or {}

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


class RetryTest(unittest.TestCase):
    def setUp(self):
        env = mock.patch.dict("os.environ", {"COINGECKO_API_KEY": "teste"})
        env.start()
        self.addCleanup(env.stop)

    def test_retry_em_429_depois_sucesso(self):
        respostas = [FakeResponse(429), FakeResponse(429), FakeResponse(200, [{"id": "bitcoin"}])]
        with mock.patch.object(client.requests, "get", side_effect=respostas) as get, \
             mock.patch.object(client.time, "sleep") as sleep:
            dados = client.fetch_markets()
        self.assertEqual(dados, [{"id": "bitcoin"}])
        self.assertEqual(get.call_count, 3)
        self.assertEqual(client.tentativas_ultima_chamada, 3)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [2, 4])

    def test_respeita_retry_after(self):
        respostas = [FakeResponse(429, headers={"Retry-After": "7"}), FakeResponse(200, [])]
        with mock.patch.object(client.requests, "get", side_effect=respostas), \
             mock.patch.object(client.time, "sleep") as sleep:
            client.fetch_markets()
        sleep.assert_called_once_with(7)

    def test_erro_400_nao_faz_retry(self):
        with mock.patch.object(client.requests, "get", return_value=FakeResponse(400)) as get, \
             mock.patch.object(client.time, "sleep"):
            with self.assertRaises(RuntimeError):
                client.fetch_markets()
        self.assertEqual(get.call_count, 1)

    def test_desiste_apos_max_retries(self):
        with mock.patch.object(client.requests, "get", return_value=FakeResponse(429)), \
             mock.patch.object(client.time, "sleep"):
            with self.assertRaises(RuntimeError):
                client.fetch_markets()
                
    def test_nao_espera_apos_ultima_tentativa(self):
        with mock.patch.object(client.requests, "get", return_value=FakeResponse(429)), \
            mock.patch.object(client.time, "sleep") as sleep:
            with self.assertRaises(RuntimeError):
                client.fetch_markets()
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [2, 4, 8, 16])


if __name__ == "__main__":
    unittest.main()