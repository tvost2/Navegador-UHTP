import sys
import threading
from PyQt5.QtWidgets import QApplication
from htup1 import NavegadorSeguro

# ===== Listener dummy =====
def netmind_loop():
    import time
    while True: time.sleep(5)

def socks5_listener():
    import time
    while True: time.sleep(5)

# ===== Execução =====
if __name__ == "__main__":
    threading.Thread(target=socks5_listener, daemon=True).start()
    threading.Thread(target=netmind_loop, daemon=True).start()

    app = QApplication(sys.argv)
    navegador = NavegadorSeguro()
    navegador.show()
    sys.exit(app.exec_())