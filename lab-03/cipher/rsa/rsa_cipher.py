from pathlib import Path

import rsa


class RSACipher:
    """RSA operations with PEM keys stored in cipher/rsa/keys."""

    def __init__(self):
        self.keys_dir = Path(__file__).resolve().parent / "keys"
        self.private_key_path = self.keys_dir / "private_key.pem"
        self.public_key_path = self.keys_dir / "public_key.pem"

    def generate_keys(self):
        self.keys_dir.mkdir(parents=True, exist_ok=True)
        public_key, private_key = rsa.newkeys(2048)
        self.public_key_path.write_bytes(public_key.save_pkcs1("PEM"))
        self.private_key_path.write_bytes(private_key.save_pkcs1("PEM"))

    def load_keys(self):
        if not self.private_key_path.exists() or not self.public_key_path.exists():
            raise FileNotFoundError("RSA keys are missing. Generate keys first.")
        private_key = rsa.PrivateKey.load_pkcs1(self.private_key_path.read_bytes())
        public_key = rsa.PublicKey.load_pkcs1(self.public_key_path.read_bytes())
        return private_key, public_key

    @staticmethod
    def encrypt(message, key):
        return rsa.encrypt(message.encode("utf-8"), key)

    @staticmethod
    def decrypt(ciphertext, key):
        return rsa.decrypt(ciphertext, key).decode("utf-8")

    @staticmethod
    def sign(message, private_key):
        return rsa.sign(message.encode("utf-8"), private_key, "SHA-256")

    @staticmethod
    def verify(message, signature, public_key):
        try:
            rsa.verify(message.encode("utf-8"), signature, public_key)
            return True
        except rsa.VerificationError:
            return False
