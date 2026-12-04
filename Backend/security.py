
import base64
import hashlib
from importlib import import_module


def _crypto_modules():
    """Import the optional crypto dependency only when a crypto operation runs."""
    try:
        ed25519 = import_module("cryptography.hazmat.primitives.asymmetric.ed25519")
        serialization = import_module("cryptography.hazmat.primitives.serialization")
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "Device key operations require the 'cryptography' package; "
            "install it with 'python -m pip install cryptography'."
        ) from exc
    return ed25519, serialization


def generate_device_keys():
    ed25519, serialization = _crypto_modules()

    # Generate a new Ed25519 private key
    private_key = ed25519.Ed25519PrivateKey.generate()

    # Get the matching public key
    public_key = private_key.public_key()

    # Convert private key into bytes
    private_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption()
    )

    # Convert public key into bytes
    public_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )

    return {
        "private_key": base64.b64encode(private_bytes).decode(),
        "public_key": base64.b64encode(public_bytes).decode()
    }


def sign_challenge(private_key_text, nonce):
    ed25519, _ = _crypto_modules()
    private_bytes = base64.b64decode(private_key_text)

    private_key = ed25519.Ed25519PrivateKey.from_private_bytes(private_bytes)

    signature = private_key.sign(nonce.encode())

    return base64.b64encode(signature).decode()


def verify_challenge(public_key_text, nonce, signature_text):
    try:
        ed25519, _ = _crypto_modules()
        public_bytes = base64.b64decode(public_key_text)
        signature = base64.b64decode(signature_text)

        public_key = ed25519.Ed25519PublicKey.from_public_bytes(public_bytes)

        public_key.verify(signature, nonce.encode())

        return True

    except Exception:
        return False


def hash_nonce(nonce):
    return hashlib.sha256(nonce.encode()).hexdigest()
