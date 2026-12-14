from pathlib import Path
import sys
from PySide6 import QtWidgets
from PySide6.QtWidgets import QMainWindow
from ventana_ui import Ui_MainWindow


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self.cargar_estilo("estilo.qss")
        self.cargar_canciones()

        self.btn_play.clicked.connect(self.play)
        self.btn_pause.clicked.connect(self.pause)
        self.btn_stop.clicked.connect(self.stop)
        self.btn_prev.clicked.connect(self.anterior)
        self.btn_next.clicked.connect(self.siguiente)
        self.btn_crear_playlist.clicked.connect(self.crear_playlist)
        self.slider_volumen.valueChanged.connect(self.cambiar_volumen)
        self.lista_canciones.currentItemChanged.connect(self.seleccionar_cancion)

    def cargar_estilo(self, ruta):
        archivo = Path(ruta)
        if archivo.exists():
            self.setStyleSheet(archivo.read_text(encoding="utf-8"))

    def cargar_canciones(self):
        carpeta = Path("audio")
        if carpeta.exists():
            for arch in sorted(list(carpeta.glob("*.wav")) + list(carpeta.glob("*.mp3"))):
                self.lista_canciones.addItem(arch.name)
            if self.lista_canciones.count() > 0:
                self.lista_canciones.setCurrentRow(0)

    def seleccionar_cancion(self, actual, anterior):
        if actual is not None:
            self.lbl_titulo.setText(f"Cancion: {actual.text()}")

    def play(self):
        item = self.lista_canciones.currentItem()
        if item:
            self.lbl_titulo.setText(f"Reproduciendo: {item.text()}")

    def pause(self):
        self.statusbar.showMessage("Pausa")

    def stop(self):
        self.statusbar.showMessage("Detenido")

    def anterior(self):
        fila = self.lista_canciones.currentRow()
        if fila > 0:
            self.lista_canciones.setCurrentRow(fila - 1)

    def siguiente(self):
        fila = self.lista_canciones.currentRow()
        if fila < self.lista_canciones.count() - 1:
            self.lista_canciones.setCurrentRow(fila + 1)

    def cambiar_volumen(self, valor):
        self.lbl_volumen.setText(f"Volumen: {valor}%")

    def crear_playlist(self):
        nombre = self.txt_nueva_playlist.text().strip()
        if nombre:
            self.lista_playlists.addItem(nombre)
            self.txt_nueva_playlist.clear()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())