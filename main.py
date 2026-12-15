from pathlib import Path
import sys

from PySide6 import QtWidgets
from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFileDialog,
    QInputDialog,
    QMainWindow,
    QMenu,
    QMessageBox,
)

from library_manager import GestorBiblioteca
from motor_audio import MotorAudio
from ventana_ui import Ui_MainWindow

CARPETA = Path(__file__).resolve().parent
EXTENSIONES = ("*.wav", "*.mp3", "*.ogg", "*.flac", "*.m4a", "*.mpeg")
FILTRO_AUDIO = f"Audio ({' '.join(EXTENSIONES)});;Todos los archivos (*)"


def formato_tiempo(ms):
    seg = max(0, ms) // 1000
    return f"{seg // 60:02d}:{seg % 60:02d}"


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)

        self.motor = MotorAudio(self)
        self.gestor = GestorBiblioteca(
            carpeta_audio=CARPETA / "audio",
            archivo_json=CARPETA / "playlists.json",
        )
        self.canciones = []
        self.biblioteca = []
        self.playlist_actual = None  # None = todas las canciones de la biblioteca

        self.cargar_estilo(CARPETA / "estilo.qss")
        self.crear_menu_archivo()
        self.cargar_biblioteca()
        self.cargar_playlists_ui()
        self.cargar_cola()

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
        self.lista_canciones.setContextMenuPolicy(Qt.CustomContextMenu)
        self.lista_canciones.customContextMenuRequested.connect(self.menu_canciones)

        self.lista_playlists.currentItemChanged.connect(self.cambiar_playlist)
        self.lista_playlists.setContextMenuPolicy(Qt.CustomContextMenu)
        self.lista_playlists.customContextMenuRequested.connect(self.menu_playlists)

        # atajos solo cuando la lista de playlists tiene el foco (antes Supr borraba desde cualquier lado)
        atajo_f2 = QShortcut(QKeySequence("F2"), self.lista_playlists)
        atajo_f2.setContext(Qt.WidgetShortcut)
        atajo_f2.activated.connect(self.renombrar_playlist)
        atajo_supr = QShortcut(QKeySequence(QKeySequence.StandardKey.Delete), self.lista_playlists)
        atajo_supr.setContext(Qt.WidgetShortcut)
        atajo_supr.activated.connect(self.eliminar_playlist)
        atajo_supr_cancion = QShortcut(
            QKeySequence(QKeySequence.StandardKey.Delete), self.lista_canciones
        )
        atajo_supr_cancion.setContext(Qt.WidgetShortcut)
        atajo_supr_cancion.activated.connect(self.tecla_suprimir_cancion)

        self.motor.estado_cambiado.connect(self.actualizar_estado)
        self.motor.posicion_cambiada.connect(self.actualizar_tiempo)
        self.motor.cancion_terminada.connect(self.siguiente)
        self.motor.error.connect(lambda msg: self.statusbar.showMessage(f"Error: {msg}"))

        if self.canciones:
            self.lista_canciones.setCurrentRow(0)

    def _guardar_json(self):
        if hasattr(self.gestor, "guardar_playlists"):
            self.gestor.guardar_playlists()

    def cargar_estilo(self, ruta):
        if ruta.exists():
            self.setStyleSheet(ruta.read_text(encoding="utf-8"))

    def crear_menu_archivo(self):
        # La menubar del .ui venia vacia: sin esto solo se podia cargar con clic derecho
        menu = self.menubar.addMenu("Archivo")
        act_archivos = menu.addAction("Agregar canciones...")
        act_archivos.setShortcut(QKeySequence("Ctrl+O"))
        act_archivos.triggered.connect(self.cargar_archivos)
        act_carpeta = menu.addAction("Agregar carpeta...")
        act_carpeta.setShortcut(QKeySequence("Ctrl+Shift+O"))
        act_carpeta.triggered.connect(self.cargar_carpeta)

    def _agregar_rutas(self, rutas, desde_usuario=False):
        """Agrega rutas validas a la biblioteca y las guarda en el JSON.
        Devuelve la lista de rutas validas (nuevas o que ya estaban).
        desde_usuario=True: el usuario la eligio en el dialogo, asi que se
        vuelve a mostrar aunque la hubiera eliminado antes."""
        exts = {e.replace("*", "") for e in EXTENSIONES}
        validas = []
        for r in rutas:
            p = Path(r).resolve()
            if not (p.is_file() and p.suffix.lower() in exts):
                continue
            if desde_usuario:
                self.gestor.restaurar(p)
            elif str(p) in self.gestor.eliminadas:
                continue  # eliminada por el usuario: no recargarla desde audio/
            validas.append(p)
            if p not in self.biblioteca:
                self.biblioteca.append(p)
        self.biblioteca.sort(key=lambda p: p.name.lower())
        # sincronizar con el gestor para que la biblioteca persista en disco
        self.gestor.agregar_archivos([str(p) for p in validas])
        return validas

    def cargar_biblioteca(self):
        carpeta = CARPETA / "audio"
        if not carpeta.exists():
            self.statusbar.showMessage(f"No existe la carpeta {carpeta}")
        else:
            self._agregar_rutas(a for ext in EXTENSIONES for a in carpeta.glob(ext))
        # canciones agregadas desde la interfaz en sesiones anteriores (playlists.json)
        self._agregar_rutas(self.gestor.biblioteca)

    def _despues_de_cargar(self, validas, origen):
        if not validas:
            self.statusbar.showMessage(f"{origen}: no se encontro audio compatible")
            return
        self._guardar_json()
        if self.playlist_actual is not None:
            # si hay una playlist abierta, las canciones tambien se agregan a ella
            for p in validas:
                self.gestor.agregar_cancion_a_playlist(self.playlist_actual, p)
            destino = f"'{self.playlist_actual}'"
        else:
            destino = "la biblioteca"
        self.cargar_cola()
        self.statusbar.showMessage(f"{origen}: {len(validas)} cancion(es) en {destino}")

    def cargar_archivos(self):
        archivos, _ = QFileDialog.getOpenFileNames(
            self, "Seleccionar canciones", str(CARPETA / "audio"), FILTRO_AUDIO
        )
        if not archivos:
            return
        self._despues_de_cargar(self._agregar_rutas(archivos, desde_usuario=True), "Archivos")

    def cargar_carpeta(self):
        carpeta = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta")
        if not carpeta:
            return
        # rglob: tambien busca en subcarpetas
        encontrados = [a for ext in EXTENSIONES for a in Path(carpeta).rglob(ext)]
        self._despues_de_cargar(self._agregar_rutas(encontrados, desde_usuario=True), "Carpeta")

    def cargar_playlists_ui(self):
        self.lista_playlists.blockSignals(True)
        self.lista_playlists.clear()
        self.lista_playlists.addItem("Todas las canciones")
        fila_activa = 0
        for i, nombre in enumerate(self.gestor.playlists, start=1):
            self.lista_playlists.addItem(nombre)
            if nombre == self.gestor.lista_activa:
                fila_activa = i
        # restaurar la ultima cola activa guardada en el JSON
        self.playlist_actual = self.gestor.lista_activa if fila_activa else None
        self.lista_playlists.setCurrentRow(fila_activa)
        self.lista_playlists.blockSignals(False)

    def cargar_cola(self):
        self.lista_canciones.blockSignals(True)
        self.lista_canciones.clear()

        if self.playlist_actual is None:
            self.canciones = list(self.biblioteca)
        else:
            rutas = [Path(r) for r in self.gestor.playlists.get(self.playlist_actual, [])]
            self.canciones = [r for r in rutas if r.exists()]

        for arch in self.canciones:
            self.lista_canciones.addItem(arch.stem)

        self.lista_canciones.blockSignals(False)

        if self.canciones:
            self.lista_canciones.setCurrentRow(0)
            self.seleccionar_cancion(0)
        else:
            self.motor.stop()
            self.lbl_titulo.setText("Cancion: ninguna")
            self.lbl_caratula.setText("Sin canciones")

    def cambiar_playlist(self, actual, _anterior):
        if actual is None:
            return
        if actual.text() == "Todas las canciones":
            self.playlist_actual = None
        else:
            self.playlist_actual = actual.text()
        self.gestor.lista_activa = self.playlist_actual
        self._guardar_json()
        self.cargar_cola()

    def crear_playlist(self):
        nombre = self.txt_nueva_playlist.text().strip()
        if not nombre:
            return

        if self.gestor.crear_playlist(nombre):
            self.lista_playlists.addItem(nombre)
            self.txt_nueva_playlist.clear()
            self._guardar_json()
            self.statusbar.showMessage(f"Playlist '{nombre}' guardada")
        else:
            self.statusbar.showMessage("Esa playlist ya existe o no es valida")

    def renombrar_playlist(self):
        item = self.lista_playlists.currentItem()
        if item is None or item.text() == "Todas las canciones":
            self.statusbar.showMessage("Selecciona una playlist para renombrar")
            return

        actual = item.text()
        nuevo, ok = QInputDialog.getText(
            self, "Renombrar playlist", "Nuevo nombre:", text=actual
        )
        if not ok:
            return

        nuevo = nuevo.strip()
        if not nuevo or nuevo == actual or nuevo in self.gestor.playlists:
            self.statusbar.showMessage("Nombre no valido o repetido")
            return

        self.gestor.editar_playlist(actual, nuevo)  # renombra, ajusta lista_activa y guarda
        item.setText(nuevo)
        if self.playlist_actual == actual:
            self.playlist_actual = nuevo
        self.statusbar.showMessage(f"Playlist renombrada a '{nuevo}'")

    def eliminar_playlist(self):
        item = self.lista_playlists.currentItem()
        if item is None or item.text() == "Todas las canciones":
            self.statusbar.showMessage("Selecciona una playlist para eliminar")
            return

        nombre = item.text()
        resp = QMessageBox.question(
            self,
            "Eliminar playlist",
            f"¿Eliminar la playlist '{nombre}'?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if resp != QMessageBox.Yes:
            return

        self.gestor.eliminar_playlist(nombre)  # borra, limpia lista_activa y guarda
        self.lista_playlists.blockSignals(True)
        self.lista_playlists.takeItem(self.lista_playlists.row(item))
        self.lista_playlists.setCurrentRow(0)
        self.lista_playlists.blockSignals(False)
        self.playlist_actual = None
        self.gestor.lista_activa = None
        self._guardar_json()
        self.cargar_cola()
        self.statusbar.showMessage(f"Playlist '{nombre}' eliminada")

    def quitar_cancion_de_playlist(self, fila):
        if self.playlist_actual is None or not 0 <= fila < len(self.canciones):
            return

        ruta = str(self.canciones[fila].resolve())
        lista = self.gestor.playlists.get(self.playlist_actual, [])
        if ruta in lista:
            lista.remove(ruta)
            self._guardar_json()
            self.cargar_cola()
            self.statusbar.showMessage(f"Cancion quitada de '{self.playlist_actual}'")

    def eliminar_cancion(self, fila):
        """Quita la cancion de la biblioteca y de todas las playlists (no borra el archivo)."""
        if not 0 <= fila < len(self.canciones):
            return
        cancion = self.canciones[fila].resolve()
        resp = QMessageBox.question(
            self,
            "Eliminar cancion",
            f"¿Eliminar '{cancion.stem}' de la biblioteca y de todas las playlists?\n"
            "(El archivo no se borra de tu computadora)",
            QMessageBox.Yes | QMessageBox.No,
        )
        if resp != QMessageBox.Yes:
            return

        if self.motor.ruta_actual == cancion:
            self.motor.stop()
        if cancion in self.biblioteca:
            self.biblioteca.remove(cancion)
        self.gestor.eliminar_de_biblioteca(cancion)  # tambien la quita de las playlists y guarda
        self.cargar_cola()
        # dejar seleccionada la cancion que quedo en su lugar
        if self.canciones:
            self.lista_canciones.setCurrentRow(min(fila, len(self.canciones) - 1))
        self.statusbar.showMessage(f"'{cancion.stem}' eliminada")

    def tecla_suprimir_cancion(self):
        # Supr en la lista de canciones: dentro de una playlist la quita de esa
        # playlist; en "Todas las canciones" la elimina de la biblioteca
        fila = self.lista_canciones.currentRow()
        if self.playlist_actual is not None:
            self.quitar_cancion_de_playlist(fila)
        else:
            self.eliminar_cancion(fila)

    def agregar_cancion_a_playlist(self, fila, nombre_playlist):
        if not 0 <= fila < len(self.canciones):
            return
        ruta = str(self.canciones[fila].resolve())
        lista = self.gestor.playlists.setdefault(nombre_playlist, [])
        if ruta not in lista:
            lista.append(ruta)
            self._guardar_json()
            self.statusbar.showMessage(f"Agregada a '{nombre_playlist}'")
            if self.playlist_actual == nombre_playlist:
                self.cargar_cola()
        else:
            self.statusbar.showMessage(f"Ya esta en '{nombre_playlist}'")

    def menu_canciones(self, pos):
        menu = QMenu(self)
        act_archivos = menu.addAction("Cargar archivos...")
        act_carpeta = menu.addAction("Cargar carpeta...")

        item = self.lista_canciones.itemAt(pos)
        fila = self.lista_canciones.row(item) if item is not None else -1

        act_quitar = None
        if fila >= 0 and self.playlist_actual is not None:
            menu.addSeparator()
            act_quitar = menu.addAction("Quitar de esta playlist")

        acciones_playlist = {}
        if fila >= 0 and self.gestor.playlists:
            if act_quitar is None:
                menu.addSeparator()
            submenu_listas = menu.addMenu("Agregar cancion a playlist")
            for nombre in self.gestor.playlists:
                acciones_playlist[submenu_listas.addAction(nombre)] = nombre

        act_eliminar = None
        if fila >= 0:
            menu.addSeparator()
            act_eliminar = menu.addAction("Eliminar de la biblioteca")

        elegida = menu.exec(self.lista_canciones.viewport().mapToGlobal(pos))
        if elegida is None:
            return

        if elegida == act_archivos:
            self.cargar_archivos()
        elif elegida == act_carpeta:
            self.cargar_carpeta()
        elif act_quitar is not None and elegida == act_quitar:
            self.quitar_cancion_de_playlist(fila)
        elif elegida in acciones_playlist:
            self.agregar_cancion_a_playlist(fila, acciones_playlist[elegida])
        elif act_eliminar is not None and elegida == act_eliminar:
            self.eliminar_cancion(fila)


    def menu_playlists(self, pos):
        item = self.lista_playlists.itemAt(pos)
        if item is None or item.text() == "Todas las canciones":
            return
        self.lista_playlists.setCurrentItem(item)

        menu = QMenu(self)
        act_renombrar = menu.addAction("Renombrar")
        act_eliminar = menu.addAction("Eliminar")

        elegida = menu.exec(self.lista_playlists.viewport().mapToGlobal(pos))
        if elegida == act_renombrar:
            self.renombrar_playlist()
        elif elegida == act_eliminar:
            self.eliminar_playlist()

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


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())