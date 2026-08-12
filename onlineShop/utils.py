import hashlib
import hmac
import secrets


class AppError(Exception):
    def __init__(
        self,
        status_code: int,
        detail: str,
    ):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        120_000,
    )

    return f"{salt.hex()}${digest.hex()}"


def verify_password(
    password: str,
    stored_hash: str,
) -> bool:
    try:
        salt_hex, digest_hex = stored_hash.split("$", 1)

        expected_digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            120_000,
        )

        return hmac.compare_digest(
            expected_digest.hex(),
            digest_hex,
        )

    except (ValueError, TypeError):
        return False