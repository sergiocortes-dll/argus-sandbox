import json
import threading
import unittest
from http.server import HTTPServer
from urllib.request import urlopen

from cuenta.servidor import Pagina


class ApiReparto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = HTTPServer(("127.0.0.1", 0), Pagina)
        cls.hilo = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.hilo.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def pedir(self, consulta):
        puerto = self.servidor.server_address[1]
        with urlopen(f"http://127.0.0.1:{puerto}/api/reparto?{consulta}") as respuesta:
            return json.loads(respuesta.read())

    def test_propina_con_decimales(self):
        self.assertEqual(self.pedir("total=80&propina=12.5&personas=2"), {"valor": 45})

    def test_propina_entera(self):
        self.assertEqual(self.pedir("total=100&propina=10&personas=2"), {"valor": 55})


if __name__ == "__main__":
    unittest.main()
