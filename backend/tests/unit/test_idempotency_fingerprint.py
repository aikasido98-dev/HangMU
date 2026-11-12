from app.core.idempotency import request_fingerprint


def test_fingerprint_ignores_json_formatting_and_key_order() -> None:
    a = request_fingerprint("POST", "/api/v1/posts", {}, b'{"body": "xin chao", "n": 1}')
    b = request_fingerprint("post", "/api/v1/posts", {}, b'{"n":1,"body":"xin chao"}')
    assert a == b


def test_fingerprint_covers_method_route_path_params_and_body() -> None:
    base = request_fingerprint("POST", "/api/v1/posts", {}, b'{"n": 1}')
    assert base != request_fingerprint("PUT", "/api/v1/posts", {}, b'{"n": 1}')
    assert base != request_fingerprint("POST", "/api/v1/comments", {}, b'{"n": 1}')
    assert base != request_fingerprint("POST", "/api/v1/posts", {"id": "a"}, b'{"n": 1}')
    assert base != request_fingerprint("POST", "/api/v1/posts", {}, b'{"n": 2}')
    assert len(base) == 32
