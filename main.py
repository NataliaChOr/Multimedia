from pathlib import Path
import sys

from PySide6 import QtWidgets
from PySide6.QtWidgets import QMainWindow

from ventana_ui import Ui_MainWindow
from motor_audio import MotorAudio

CARPETA = Path(__file__).resolve().parent
EXTENSIONES = ("*.wav", "*.mp3", "*.ogg", "*.flac", "*.m4a")


def formato_tiempo(ms):
    seg = max(0, ms) // 1000
    return f"{seg // 60:02d}:{seg % 60:02d}"


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self.motor = MotorAudio(self)
        self.canciones = []

        self.cargar_estilo(CARPETA / "estilo.qss")
        self.cargar_canciones(CARPETA / "audio")

        self.btn_play.clicked.connect(self.play)
        self.btn_pause.clicked.connect(self.pause)
        self.btn_stop.clicked.connect(self.stop)
        self.btn_prev.clicked.connect(self.anterior)
        self.btn_next.clicked.connect(self.siguiente)
        self.btn_crear_playlist.clicked.connect(self.crear_playlist)

        self.slider_volumen.valueChanged.connect(self.cambiar_volumen)
        self.cambiar_volumen(self.slider_volumen.value())

        self.lista_canciones.currentRowChanged.connect(self.seleccionar_cancion)
        self.lista_canciones.itemDoubleClicked.connect(lambda _: self.play())

        self.motor.estado_cambiado.connect(self.actualizar_estado)
        self.motor.posicion_cambiada.connect(self.actualizar_tiempo)
        self.motor.cancion_terminada.connect(self.siguiente)
        self.motor.error.connect(lambda msg: self.statusbar.showMessage(f"Error: {msg}"))

        if self.canciones:
            self.lista_canciones.setCurrentRow(0)

    def cargar_estilo(self, ruta):
        if ruta.exists():
            self.setStyleSheet(ruta.read_text(encoding="utf-8"))

    def cargar_canciones(self, carpeta):
        if not carpeta.exists():
            self.statusbar.showMessage(f"No existe la carpeta {carpeta}")
            return
        archivos = sorted(
            (a for ext in EXTENSIONES for a in carpeta.glob(ext)),
            key=lambda p: p.name.lower(),
        )
        for arch in archivos:
            self.canciones.append(arch)
            self.lista_canciones.addItem(arch.stem)

    def seleccionar_cancion(self, fila):
        if not 0 <= fila < len(self.canciones):
            return
        seguia_sonando = self.motor.esta_reproduciendo()
        cancion = self.canciones[fila]
        self.motor.cargar(cancion)
        self.lbl_titulo.setText(f"Cancion: {cancion.stem}")
        self.lbl_caratula.setText(cancion.stem)
        if seguia_sonando:
            self.motor.play()

    def play(self):
        if self.lista_canciones.currentItem() is None:
            self.statusbar.showMessage("Selecciona una cancion")
            return
        self.motor.play()

    def pause(self):
        self.motor.pause()

    def stop(self):
        self.motor.stop()

    def anterior(self):
        if not self.canciones:
            return
        if self.motor.posicion() > 3000:
            self.motor.reiniciar()
            return
        fila = (self.lista_canciones.currentRow() - 1) % len(self.canciones)
        self.cambiar_pista(fila)

    def siguiente(self):
        if not self.canciones:
            return
        fila = (self.lista_canciones.currentRow() + 1) % len(self.canciones)
        self.cambiar_pista(fila)

    def cambiar_pista(self, fila):
        self.lista_canciones.setCurrentRow(fila)
        self.motor.play()

    def cambiar_volumen(self, valor):
        self.motor.set_volumen(valor)
        self.lbl_volumen.setText(f"Volumen: {valor}%")

    def actualizar_estado(self, estado):
        item = self.lista_canciones.currentItem()
        nombre = item.text() if item else ""
        textos = {
            "reproduciendo": f"Reproduciendo: {nombre}",
            "pausado": f"En pausa: {nombre}",
            "detenido": f"Cancion: {nombre}",
        }
        self.lbl_titulo.setText(textos[estado])
        self.statusbar.showMessage(estado.capitalize())

    def actualizar_tiempo(self, pos, dur):
        self.statusbar.showMessage(f"{formato_tiempo(pos)} / {formato_tiempo(dur)}")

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
