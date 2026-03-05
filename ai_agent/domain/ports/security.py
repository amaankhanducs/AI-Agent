"""Security ports — interfaces for password hashing and token management."""

from __future__ import annotations

from abc import ABC, abstractmethod


class IPasswordHasher(ABC):
    """Contract for password hashing operations.

    Implementations must use a cryptographically secure hashing algorithm
    such as bcrypt, argon2, or scrypt.
    """

    @abstractmethod
    def hash(self, password: str) -> str:
        """Hash a plaintext password.

        Args:
            password: The plaintext password to hash.

        Returns:
            The hashed password string.
        """
        ...

    @abstractmethod
    def verify(self, password: str, hashed_password: str) -> bool:
        """Verify a plaintext password against a hash.

        Args:
            password: The plaintext password to check.
            hashed_password: The stored hash to compare against.

        Returns:
            True if the password matches the hash.
        """
        ...


class ITokenService(ABC):
    """Contract for JWT token creation and validation."""

    @abstractmethod
    def create_token(self, data: dict[str, str | int], expires_minutes: int | None = None) -> str:
        """Create a new JWT token.

        Args:
            data: Claims to encode in the token payload.
            expires_minutes: Optional override for token expiry.

        Returns:
            Encoded JWT token string.
        """
        ...

    @abstractmethod
    def decode_token(self, token: str) -> dict[str, str | int]:
        """Decode and validate a JWT token.

        Args:
            token: The JWT token string to decode.

        Returns:
            The decoded token payload as a dictionary.

        Raises:
            AuthenticationError: If the token is invalid or expired.
        """
        ...


class IEncryptionService(ABC):
    """Contract for symmetric encryption of sensitive data (e.g., API keys)."""

    @abstractmethod
    def encrypt(self, plaintext: str) -> str:
        """Encrypt a plaintext string.

        Args:
            plaintext: The text to encrypt.

        Returns:
            The encrypted ciphertext as a base64-encoded string.
        """
        ...

    @abstractmethod
    def decrypt(self, ciphertext: str) -> str:
        """Decrypt a ciphertext string.

        Args:
            ciphertext: The encrypted text to decrypt.

        Returns:
            The original plaintext string.

        Raises:
            ValidationError: If decryption fails.
        """
        ...
