import sys

import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox

from ui.rsa import Ui_MainWindow


API_URL = "http://127.0.0.1:5000/api/rsa"


class RSAWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.btn_gen_keys.clicked.connect(self.generate_keys)
        self.ui.btn_encrypt.clicked.connect(self.encrypt)
        self.ui.btn_decrypt.clicked.connect(self.decrypt)
        self.ui.btn_sign.clicked.connect(self.sign)
        self.ui.btn_verify.clicked.connect(self.verify)

    def call_api(self, method, endpoint, **kwargs):
        try:
            response = requests.request(method, f"{API_URL}/{endpoint}", timeout=10, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            QMessageBox.critical(self, "API error", f"Không gọi được API. Hãy kiểm tra server đang chạy.\n{error}")
        except ValueError as error:
            QMessageBox.critical(self, "Response error", f"API trả về dữ liệu không hợp lệ.\n{error}")
        return None

    def generate_keys(self):
        result = self.call_api("GET", "generate_keys")
        if result:
            QMessageBox.information(self, "RSA", result.get("message", "Đã tạo khóa."))

    def encrypt(self):
        message = self.ui.txt_plain_text.toPlainText()
        if not message:
            QMessageBox.warning(self, "RSA", "Nhập nội dung cần mã hóa trước.")
            return
        result = self.call_api("POST", "encrypt", json={"message": message, "key_type": "public"})
        if result:
            self.ui.txt_cipher_text.setPlainText(result["encrypted_message"])

    def decrypt(self):
        ciphertext = self.ui.txt_cipher_text.toPlainText().strip()
        if not ciphertext:
            QMessageBox.warning(self, "RSA", "Nhập ciphertext cần giải mã trước.")
            return
        result = self.call_api("POST", "decrypt", json={"ciphertext": ciphertext, "key_type": "private"})
        if result:
            self.ui.txt_plain_text.setPlainText(result["decrypted_message"])

    def sign(self):
        message = self.ui.txt_info.toPlainText()
        if not message:
            QMessageBox.warning(self, "RSA", "Nhập thông tin cần ký trước.")
            return
        result = self.call_api("POST", "sign", json={"message": message})
        if result:
            self.ui.txt_sign.setPlainText(result["signature"])

    def verify(self):
        message = self.ui.txt_info.toPlainText()
        signature = self.ui.txt_sign.toPlainText().strip()
        if not message or not signature:
            QMessageBox.warning(self, "RSA", "Cần có thông tin và chữ ký để xác minh.")
            return
        result = self.call_api("POST", "verify", json={"message": message, "signature": signature})
        if result is not None:
            status = "Chữ ký hợp lệ." if result.get("is_verified") else "Chữ ký không hợp lệ."
            QMessageBox.information(self, "RSA verify", status)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RSAWindow()
    window.show()
    sys.exit(app.exec_())
