from pathlib import Path

from ecdsa import BadSignatureError, NIST256p, SigningKey, VerifyingKey


class ECCCipher:
    def __init__(self):
        self.keys_dir = Path(__file__).resolve().parent / "keys"
        self.private_key_path = self.keys_dir / "privateKey.pem"
        self.public_key_path = self.keys_dir / "publicKey.pem"

    def generate_keys(self):
        self.keys_dir.mkdir(parents=True, exist_ok=True)
        private_key = SigningKey.generate(curve=NIST256p)
        self.private_key_path.write_bytes(private_key.to_pem())
        self.public_key_path.write_bytes(private_key.get_verifying_key().to_pem())

    def load_keys(self):
        if not self.private_key_path.exists() or not self.public_key_path.exists():
            raise FileNotFoundError("ECC keys are missing. Click Generate Keys first.")
        private_key = SigningKey.from_pem(self.private_key_path.read_bytes())
        public_key = VerifyingKey.from_pem(self.public_key_path.read_bytes())
        return private_key, public_key

    @staticmethod
    def sign(message, private_key):
        return private_key.sign_deterministic(message.encode("utf-8"))

    @staticmethod
    def verify(message, signature, public_key):
        try:
            return public_key.verify(signature, message.encode("utf-8"))
        except BadSignatureError:
            return False
