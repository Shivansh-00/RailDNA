from backend.app.services.auth_service import create_token_pair, decode_token, hash_password, verify_password


def test_password_hash_roundtrip():
    password = "strong-password"
    hashed = hash_password(password)
    assert verify_password(password, hashed)


def test_create_and_decode_token_pair():
    tokens = create_token_pair("123", "admin")
    access_payload = decode_token(tokens["access_token"])
    assert access_payload["sub"] == "123"
    assert access_payload["role"] == "admin"
    assert access_payload["type"] == "access"
