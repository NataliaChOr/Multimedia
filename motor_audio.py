import math
from pathlib import Path

from PySide6.QtCore import QObject, QTimer, QUrl, Signal
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer


class MotorAudio(QObject):
    cancion_terminada = Signal()
    estado_cambiado = Signal(str)
    posicion_cambiada = Signal(int, int)
    error = Signal(str)

    RANGO_DB = 40

    def __init__(self, parent=None):
        super().__init__(parent)
        self.salida = QAudioOutput(self)
        self.reproductor = QMediaPlayer(self)
        self.reproductor.setAudioOutput(self.salida)
        self.ruta_actual = None

        self.reproductor.mediaStatusChanged.connect(self._on_estado_medio)
        self.reproductor.playbackStateChanged.connect(self._on_estado_reproduccion)
        self.reproductor.positionChanged.connect(self._on_posicion)
        self.reproductor.errorOccurred.connect(self._on_error)

    def cargar(self, ruta):
        ruta = Path(ruta).resolve()
        self.ruta_actual = ruta
        self.reproductor.setSource(QUrl.fromLocalFile(str(ruta)))

    def play(self):
        if self.ruta_actual is not None:
            self.reproductor.play()

    def pause(self):
        self.reproductor.pause()

    def stop(self):
        self.reproductor.stop()

    def reiniciar(self):
        self.reproductor.setPosition(0)

    def posicion(self):
        return self.reproductor.position()

    def esta_reproduciendo(self):
        return self.reproductor.playbackState() == QMediaPlayer.PlaybackState.PlayingState

    def set_volumen(self, porcentaje):
        self.salida.setVolume(self.porcentaje_a_ganancia(porcentaje))

    @classmethod
    def porcentaje_a_ganancia(cls, porcentaje):
        porcentaje = max(0, min(100, porcentaje))
        if porcentaje == 0:
            return 0.0
        decibeles = (porcentaje / 100 - 1) * cls.RANGO_DB
        return math.pow(10, decibeles / 20)

    def set_silencio(self, silencio):
        self.salida.setMuted(silencio)

    def _on_estado_medio(self, estado):
        if estado == QMediaPlayer.MediaStatus.EndOfMedia:
            # diferido: si se carga otra cancion dentro de este aviso, no suena
            QTimer.singleShot(0, self.cancion_terminada.emit)
        elif estado == QMediaPlayer.MediaStatus.InvalidMedia:
            self.error.emit(f"No se pudo leer: {self.ruta_actual.name}")

    def _on_estado_reproduccion(self, estado):
        nombres = {
            QMediaPlayer.PlaybackState.PlayingState: "reproduciendo",
            QMediaPlayer.PlaybackState.PausedState: "pausado",
            QMediaPlayer.PlaybackState.StoppedState: "detenido",
        }
        self.estado_cambiado.emit(nombres[estado])

    def _on_posicion(self, pos):
        self.posicion_cambiada.emit(pos, self.reproductor.duration())

    def _on_error(self, _codigo, mensaje):
        self.error.emit(mensaje)
