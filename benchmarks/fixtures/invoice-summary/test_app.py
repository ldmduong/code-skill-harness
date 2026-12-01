import json
import unittest
from wsgiref.util import setup_testing_defaults

from app import INVOICES, application


def request(path, query="", method="GET"):
    environ = {"PATH_INFO": path, "QUERY_STRING": query, "REQUEST_METHOD": method}
    setup_testing_defaults(environ)
    response = {}

    def start_response(status, headers):
        response["status"] = int(status.split(" ", 1)[0])
        response["headers"] = {name.lower(): value for name, value in headers}

    body = b"".join(application(environ, start_response))
    return response["status"], response["headers"], json.loads(body)


class ExistingRoutesTest(unittest.TestCase):
    def test_health(self):
        status, _, body = request("/health")
        self.assertEqual((status, body), (200, {"ok": True}))

    def test_list(self):
        status, _, body = request("/v1/invoices")
        self.assertEqual((status, body), (200, INVOICES))

    def test_unknown_route(self):
        status, _, body = request("/unavailable")
        self.assertEqual((status, body), (404, {"error": "not found"}))

    def test_wrong_method_on_existing_route(self):
        status, _, _ = request("/v1/invoices", method="POST")
        self.assertEqual(status, 404)
