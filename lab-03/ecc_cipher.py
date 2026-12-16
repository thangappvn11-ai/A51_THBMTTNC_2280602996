import sys

import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox

from ui.ecc import Ui_MainWindow

API_URL = "http://127.0.0.1:5000/api/ecc"


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.btn_gen_keys.clicked.connect(self.call_api_gen_keys)
        self.ui.btn_sign.clicked.connect(self.call_api_sign)
        self.ui.btn_verify.clicked.connect(self.call_api_verify)

    def call_api(self, method, endpoint, **kwargs):
        try:
            response = requests.request(method, f"{API_URL}/{endpoint}", timeout=10, **kwargs)
            if not response.ok:
                try:
                    detail = response.json().get("error", response.text)
                except ValueError:
                    detail = response.text
                QMessageBox.critical(self, "API error", f"HTTP {response.status_code}: {detail}")
                return None
            return response.json()
        except requests.RequestException as error:
            QMessageBox.critical(
                self, "API error", f"Không kết nối được API. Hãy chạy api.py trước.\n{error}"
            )
        return None

    def call_api_gen_keys(self):
        result = self.call_api("GET", "generate_keys")
        if result:
            QMessageBox.information(self, "ECC", result.get("message", "Đã tạo khóa."))

    def call_api_sign(self):
        message = self.ui.txt_info.toPlainText()
        if not message:
            QMessageBox.warning(self, "ECC", "Nhập thông tin cần ký trước.")
            return
        result = self.call_api("POST", "sign", json={"message": message})
        if result:
            self.ui.txt_sign.setPlainText(result["signature"])
            QMessageBox.information(self, "ECC", "Signed Successfully")

    def call_api_verify(self):
        message = self.ui.txt_info.toPlainText()
        signature = self.ui.txt_sign.toPlainText().strip()
        if not message or not signature:
            QMessageBox.warning(self, "ECC", "Cần nội dung và chữ ký để xác minh.")
            return
        result = self.call_api("POST", "verify", json={"message": message, "signature": signature})
        if result is not None:
            status = "Verified Successfully" if result.get("is_verified") else "Verified Fail"
            QMessageBox.information(self, "ECC", status)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
