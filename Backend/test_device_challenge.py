
import getpass
from security import sign_challenge

print("AdaptiveTrust - Device Challenge Signing")
print("----------------------------------------")

private_key = getpass.getpass("Enter Siva Android private key: ")
nonce = input("Enter the challenge nonce: ").strip()

signature = sign_challenge(private_key, nonce)

print("\nChallenge signature:")
print(signature)
