import json


INVOICES = [
    {"id": "i1", "customer": "acme", "status": "paid", "amount_cents": 1200},
    {"id": "i2", "customer": "acme", "status": "open", "amount_cents": 3500},
    {"id": "i3", "customer": "acme", "status": "void", "amount_cents": 900},
    {"id": "i4", "customer": "beta", "status": "paid", "amount_cents": 700},
    {"id": "i5", "customer": "team+a", "status": "open", "amount_cents": 0},
]


def json_response(start_response, status, payload):
    body = json.dumps(payload).encode("utf-8")
    start_response(status, [("Content-Type", "application/json"), ("Content-Length", str(len(body)))])
    return [body]


def application(environ, start_response):
    method = environ["REQUEST_METHOD"]
    path = environ["PATH_INFO"]
    if method == "GET" and path == "/health":
        return json_response(start_response, "200 OK", {"ok": True})
    if method == "GET" and path == "/v1/invoices":
        return json_response(start_response, "200 OK", INVOICES)
    return json_response(start_response, "404 Not Found", {"error": "not found"})
