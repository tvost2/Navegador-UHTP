import random
import time
from datetime import datetime
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from PyQt5.QtWidgets import QMainWindow, QLineEdit, QToolBar, QTabWidget, QMenu, QAction
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineDownloadItem
from PyQt5.QtCore import QUrl, Qt

CAMADAS = 15
QUANTIDADE_IPS = 200

def gerar_ips_fake():
    return [f"10.66.{i // 254}.{i % 254 + 1}" for i in range(QUANTIDADE_IPS)]

def gerar_rede_onion(ips):
    return [
        {
            "layer": i + 1,
            "ip": ip,
            "active": True,
            "last_seen": datetime.utcnow().isoformat(),
            "key": AESGCM.generate_key(bit_length=256)
        } for i, ip in enumerate(random.sample(ips, CAMADAS))
    ]

def simular_trafego(circuito, destino):
    for hop in circuito:
        print(f"🔒 Camada {hop['layer']} → {hop['ip']}")
        time.sleep(random.uniform(0.01, 0.03))
    print(f"📡 Chegou em {destino} via {len(circuito)} camadas!")
    return f"<html><head><title>HTUP - {destino}</title></head><body style='background:#000;color:#0f0;font-family:monospace;'><h1>HTUP://{destino}</h1><p>Conectado via circuito Onion com {len(circuito)} camadas.</p></body></html>"

class NavegadorSeguro(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🧠 NetMind HTUP Browser")
        self.resize(1200, 800)
        self.favoritos = []

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.tabs.removeTab)
        self.tabs.currentChanged.connect(self.atualizar_url)
        self.setCentralWidget(self.tabs)

        # Barra de navegação
        barra = QToolBar()
        self.url_input = QLineEdit()
        self.url_input.returnPressed.connect(self.carregar_url)
        barra.addWidget(self.url_input)

        # Botões básicos
        self.btn_nova = QAction("Nova Aba", self)
        self.btn_nova.triggered.connect(lambda: self.nova_aba("https://google.com"))
        barra.addAction(self.btn_nova)

        self.btn_voltar = QAction("◀ Voltar", self)
        self.btn_voltar.triggered.connect(self.voltar)
        barra.addAction(self.btn_voltar)

        self.btn_avancar = QAction("▶ Avançar", self)
        self.btn_avancar.triggered.connect(self.avancar)
        barra.addAction(self.btn_avancar)

        self.btn_atualizar = QAction("⟳ Atualizar", self)
        self.btn_atualizar.triggered.connect(self.atualizar_aba)
        barra.addAction(self.btn_atualizar)

        self.addToolBar(barra)
        self.nova_aba("https://google.com")

    def nova_aba(self, url):
        navegador = QWebEngineView()
        navegador.load(QUrl(url))
        index = self.tabs.addTab(navegador, "Carregando...")
        self.tabs.setCurrentIndex(index)
        navegador.urlChanged.connect(self.atualizar_url)
        navegador.titleChanged.connect(lambda title: self.tabs.setTabText(index, title[:30]))
        navegador.setContextMenuPolicy(Qt.CustomContextMenu)
        navegador.customContextMenuRequested.connect(self.menu_contexto)
        navegador.page().profile().downloadRequested.connect(self.handle_download)

    def carregar_url(self):
        url = self.url_input.text().strip()
        if not url:
            return
        if url.startswith("htup://"):
            self.rotear_htup(url)
            return
        if not url.startswith("http"):
            url = "https://" + url
        aba = self.tabs.currentWidget()
        if isinstance(aba, QWebEngineView):
            aba.load(QUrl(url))

    def atualizar_url(self):
        aba = self.tabs.currentWidget()
        if isinstance(aba, QWebEngineView):
            self.url_input.setText(aba.url().toString())

    def menu_contexto(self, pos):
        aba = self.tabs.currentWidget()
        if not isinstance(aba, QWebEngineView):
            return
        menu = QMenu()
        menu.addAction("⭐ Adicionar aos Favoritos", lambda: self.adicionar_favorito(aba.url().toString()))
        menu.exec_(aba.mapToGlobal(pos))

    def adicionar_favorito(self, url):
        if url not in self.favoritos:
            self.favoritos.append(url)
            print(f"⭐ Favorito: {url}")

    def handle_download(self, item: QWebEngineDownloadItem):
        item.accept()
        print(f"⬇️ Download: {item.url().toString()} → {item.path()}")

    def rotear_htup(self, url):
        destino = url.replace("htup://", "")
        circuito = gerar_rede_onion(gerar_ips_fake())
        html = simular_trafego(circuito, destino)
        aba = self.tabs.currentWidget()
        if isinstance(aba, QWebEngineView):
            aba.setHtml(html, baseUrl=QUrl(url))
            self.url_input.setText(url)

    # ===== Funções de navegação =====
    def voltar(self):
        aba = self.tabs.currentWidget()
        if isinstance(aba, QWebEngineView):
            aba.back()

    def avancar(self):
        aba = self.tabs.currentWidget()
        if isinstance(aba, QWebEngineView):
            aba.forward()

    def atualizar_aba(self):
        aba = self.tabs.currentWidget()
        if isinstance(aba, QWebEngineView):
            aba.reload()