
import base64
import getpass

from cryptography.hazmat.primitives.asymmetric.ed25519 import (Ed25519PrivateKey) #pyright:ignore
from cryptography.hazmat.primitives import serialization #pyright:ignore


print("AdaptiveTrust - Device Key Verification")
print("---------------------------------------")

private_key_text = getpass.getpass(
    "Enter your saved Siva Android private key: "
)

try:
    private_bytes = base64.b64decode(
        private_key_text,
        validate=True
    )

    private_key = Ed25519PrivateKey.from_private_bytes(
        private_bytes
    )

    public_key = private_key.public_key()

    public_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )

    public_key_text = base64.b64encode(
        public_bytes
    ).decode()

    print("\nDerived public key:")
    print(public_key_text)

    print("\nCompare this with the public_key stored")
    print("for Siva Android in your PostgreSQL devices table.")

except Exception:
    print("\nInvalid private key or incorrect format.")
