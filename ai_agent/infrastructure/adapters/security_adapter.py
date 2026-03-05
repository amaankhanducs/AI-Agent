"""Security adapters — bcrypt password hashing, JWT tokens, and Fernet encryption."""

from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone

import bcrypt
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from jose import JWTError, jwt

from ai_agent.domain.exceptions import AuthenticationError, ValidationError
from ai_agent.domain.ports.security import IEncryptionService, IPasswordHasher, ITokenService


class BcryptPasswordHasher(IPasswordHasher):
    """Password hashing using bcrypt directly.

    Provides secure, salted password hashing suitable for production use.
    Truncates passwords to 72 bytes (bcrypt's internal limit).
    """

    def hash(self, password: str) -> str:
        """Hash a plaintext password using bcrypt.

        Args:
            password: The plaintext password to hash.

        Returns:
            The bcrypt hash string.
        """
        password_bytes = password.encode("utf-8")[:72]
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password_bytes, salt).decode("utf-8")

    def verify(self, password: str, hashed_password: str) -> bool:
        """Verify a plaintext password against a bcrypt hash.

        Args:
            password: The plaintext password to verify.
            hashed_password: The stored bcrypt hash.

        Returns:
            True if the password matches.
        """
        password_bytes = password.encode("utf-8")[:72]
        return bcrypt.checkpw(password_bytes, hashed_password.encode("utf-8"))


class JWTTokenService(ITokenService):
    """JWT token creation and validation using python-jose.

    Tokens are signed with HS256 and include standard exp/iat claims.
    """

    def __init__(
        self,
        secret_key: str,
        algorithm: str = "HS256",
        default_expire_minutes: int = 10080,
    ) -> None:
        self._secret_key = secret_key
        self._algorithm = algorithm
        self._default_expire_minutes = default_expire_minutes

    def create_token(
        self,
        data: dict[str, str | int],
        expires_minutes: int | None = None,
    ) -> str:
        """Create a signed JWT token.

        Args:
            data: Claims to encode in the token payload.
            expires_minutes: Token validity in minutes. Uses default if None.

        Returns:
            The encoded JWT token string.
        """
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=expires_minutes or self._default_expire_minutes
        )
        to_encode.update({"exp": int(expire.timestamp()), "iat": int(datetime.now(timezone.utc).timestamp())})
        return jwt.encode(to_encode, self._secret_key, algorithm=self._algorithm)

    def decode_token(self, token: str) -> dict[str, str | int]:
        """Decode and validate a JWT token.

        Args:
            token: The JWT token string.

        Returns:
            The decoded claims dictionary.

        Raises:
            AuthenticationError: If the token is invalid or expired.
        """
        try:
            payload: dict[str, str | int] = jwt.decode(
                token, self._secret_key, algorithms=[self._algorithm]
            )
            return payload
        except JWTError as exc:
            raise AuthenticationError(
                message=f"Invalid or expired token: {exc}",
                code="INVALID_TOKEN",
            ) from exc


class FernetEncryptionService(IEncryptionService):
    """Symmetric encryption using Fernet with PBKDF2 key derivation.

    The secret key is processed through PBKDF2HMAC to derive a
    proper 32-byte Fernet key, making it safe to use arbitrary
    strings as encryption secrets.
    """

    def __init__(self, secret_key: str, salt: str = "change-this-salt-per-deployment") -> None:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt.encode("utf-8"),
            iterations=480_000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(secret_key.encode()))
        self._fernet = Fernet(key)

    def encrypt(self, plaintext: str) -> str:
        """Encrypt a plaintext string using Fernet.

        Args:
            plaintext: The text to encrypt.

        Returns:
            Base64-encoded ciphertext string.
        """
        return self._fernet.encrypt(plaintext.encode()).decode()

    def decrypt(self, ciphertext: str) -> str:
        """Decrypt a Fernet-encrypted ciphertext.

        Args:
            ciphertext: The encrypted text.

        Returns:
            The original plaintext.

        Raises:
            ValidationError: If decryption fails.
        """
        try:
            return self._fernet.decrypt(ciphertext.encode()).decode()
        except InvalidToken as exc:
            raise ValidationError(
                message="Failed to decrypt value — invalid key or corrupted data",
                code="DECRYPTION_FAILED",
            ) from exc
