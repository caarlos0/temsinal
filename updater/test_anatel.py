import io
import unittest
import zipfile
from unittest.mock import patch
from urllib import parse
from urllib.error import HTTPError

import anatel


class Response(io.BytesIO):
    def __init__(self, body=b"", headers=None):
        super().__init__(body)
        self.headers = headers or {}


class AnatelFetchTest(unittest.TestCase):
    def test_fetch_state_identifies_client_and_preserves_session(self):
        csv_data = (
            "NomeEntidade|Tecnologia|Latitude|Longitude|"
            "DataPrimeiroLicenciamento|Municipio.NomeMunicipio\n"
            "CLARO S.A.|LTE|-9.9|-67.8|2020-01-01|Rio Branco\n"
        )
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as zf:
            zf.writestr("AC.csv", csv_data)

        requests = []

        def urlopen(req, timeout):
            requests.append(req)
            if req.full_url.endswith("/licenciamento.php"):
                return Response(headers={"Set-Cookie": "PHPSESSID=test; Path=/"})

            if req.get_header("Cookie") != "PHPSESSID=test":
                self.fail(f"Missing session cookie on {req.full_url}")

            if "jf_getMunicipios.php" in req.full_url:
                user_agent = req.get_header("User-agent") or "Python-urllib"
                if user_agent.startswith("Python-urllib"):
                    raise HTTPError(req.full_url, 403, "Forbidden", None, None)
                self.assertEqual(
                    parse.parse_qs(parse.urlsplit(req.full_url).query), {"CodUF": ["12"]}
                )
                return Response(b"[]")
            if req.full_url.endswith("/export_licenciamento.php"):
                self.assertEqual(parse.parse_qs(req.data.decode())["fa_uf"], ["AC"])
                return Response(b'{"redirectUrl": "/exports/AC.zip"}')
            if req.full_url.endswith("/exports/AC.zip"):
                return Response(archive.getvalue())
            self.fail(f"Unexpected request: {req.full_url}")

        with patch.object(anatel.request, "urlopen", side_effect=urlopen), patch.object(
            anatel, "MAX_RETRIES", 1
        ):
            rows = anatel.fetch_state_with_retry("AC")

        user_agents = [req.get_header("User-agent") for req in requests]
        self.assertEqual(len(user_agents), 4, user_agents)
        self.assertTrue(
            all(agent and agent.startswith("TemSinal/") for agent in user_agents),
            user_agents,
        )
        self.assertEqual(len(set(user_agents)), 1, user_agents)
        self.assertEqual(
            anatel.rows_to_antennas(rows),
            [
                {
                    "operadora": "Claro",
                    "tecnologia": "4G",
                    "municipio": "Rio Branco",
                    "lat": -9.9,
                    "lon": -67.8,
                    "data": "01/01/2020",
                    "nova": False,
                }
            ],
        )


if __name__ == "__main__":
    unittest.main()
