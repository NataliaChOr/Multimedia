import json
from pathlib import Path

EXTENSIONES = [".mp3", ".wav", ".ogg", ".flac", ".m4a", ".mpeg"]


class GestorBiblioteca:
    def __init__(self, carpeta_audio="audio", archivo_json="playlists.json"):
        self.carpeta_audio = Path(carpeta_audio)
        self.archivo_json = Path(archivo_json)
        self.biblioteca = []        # Rutas de canciones cargadas (str)
        self.playlists = {}         # Ejemplo: {"Rock": ["ruta1.mp3", "ruta2.wav"]}
        self.lista_activa = None    # None significa que se usa la biblioteca general
        self.eliminadas = []        # Canciones quitadas de la biblioteca (no se borran del disco)

        self.cargar_carpeta(self.carpeta_audio)
        self.cargar_playlists()

    def cargar_carpeta(self, carpeta):
        ruta = Path(carpeta)
        if not ruta.exists():
            return

        for archivo in sorted(ruta.iterdir()):
            if archivo.is_file() and archivo.suffix.lower() in EXTENSIONES:
                texto_ruta = str(archivo.resolve())
                if texto_ruta not in self.biblioteca:
                    self.biblioteca.append(texto_ruta)

    def agregar_archivos(self, rutas):
        for r in rutas:
            archivo = Path(r)
            if archivo.is_file() and archivo.suffix.lower() in EXTENSIONES:
                texto_ruta = str(archivo.resolve())
                if texto_ruta not in self.biblioteca:
                    self.biblioteca.append(texto_ruta)

    def crear_playlist(self, nombre):
        nombre = nombre.strip()
        if nombre and nombre not in self.playlists:
            self.playlists[nombre] = []
            self.guardar_playlists()
            return True
        return False

    def editar_playlist(self, nombre_actual, nombre_nuevo):
        nombre_nuevo = nombre_nuevo.strip()
        if nombre_actual in self.playlists and nombre_nuevo and nombre_nuevo not in self.playlists:
            self.playlists[nombre_nuevo] = self.playlists.pop(nombre_actual)
            if self.lista_activa == nombre_actual:
                self.lista_activa = nombre_nuevo
            self.guardar_playlists()
            return True
        return False

    def eliminar_playlist(self, nombre):
        if nombre in self.playlists:
            del self.playlists[nombre]
            if self.lista_activa == nombre:
                self.lista_activa = None
            self.guardar_playlists()
            return True
        return False

    def agregar_cancion_a_playlist(self, nombre_playlist, ruta_cancion):
        if nombre_playlist in self.playlists:
            ruta_limpia = str(Path(ruta_cancion).resolve())
            if ruta_limpia not in self.playlists[nombre_playlist]:
                self.playlists[nombre_playlist].append(ruta_limpia)
                self.guardar_playlists()
                return True
        return False

    def quitar_cancion_de_playlist(self, nombre_playlist, indice):
        if nombre_playlist in self.playlists:
            canciones = self.playlists[nombre_playlist]
            if 0 <= indice < len(canciones):
                canciones.pop(indice)
                self.guardar_playlists()
                return True
        return False

    def eliminar_de_biblioteca(self, ruta_cancion):
        # Quita la cancion de la biblioteca y de todas las playlists.
        # El archivo NO se borra del disco; se recuerda para no volver a cargarlo de audio/.
        ruta_limpia = str(Path(ruta_cancion).resolve())
        if ruta_limpia in self.biblioteca:
            self.biblioteca.remove(ruta_limpia)
        for canciones in self.playlists.values():
            while ruta_limpia in canciones:
                canciones.remove(ruta_limpia)
        if ruta_limpia not in self.eliminadas:
            self.eliminadas.append(ruta_limpia)
        self.guardar_playlists()

    def restaurar(self, ruta_cancion):
        # Si el usuario vuelve a agregar una cancion eliminada, deja de estar oculta
        ruta_limpia = str(Path(ruta_cancion).resolve())
        if ruta_limpia in self.eliminadas:
            self.eliminadas.remove(ruta_limpia)

    def obtener_cola_activa(self):
        # Devuelve las canciones de la lista seleccionada o toda la biblioteca
        if self.lista_activa and self.lista_activa in self.playlists:
            return self.playlists[self.lista_activa]
        return self.biblioteca

    def guardar_playlists(self):
        datos = {
            "biblioteca": self.biblioteca,
            "eliminadas": self.eliminadas,
            "playlists": self.playlists,
            "lista_activa": self.lista_activa
        }
        with open(self.archivo_json, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)

    def cargar_playlists(self):
        if not self.archivo_json.exists():
            return
        with open(self.archivo_json, "r", encoding="utf-8") as f:
            datos = json.load(f)
        self.playlists = datos.get("playlists", {})
        # canciones agregadas desde la interfaz en sesiones anteriores
        self.agregar_archivos(datos.get("biblioteca", []))
        self.eliminadas = datos.get("eliminadas", [])
        self.biblioteca = [r for r in self.biblioteca if r not in self.eliminadas]
        activa = datos.get("lista_activa")
        if activa in self.playlists:
            self.lista_activa = activa