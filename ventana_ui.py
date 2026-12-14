# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'ventana.ui'
##
## Created by: Qt User Interface Compiler version 6.12.1
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QFrame, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QMainWindow, QMenuBar,
    QPushButton, QSizePolicy, QSlider, QStatusBar,
    QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(740, 420)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.lbl_titulo = QLabel(self.centralwidget)
        self.lbl_titulo.setObjectName(u"lbl_titulo")
        self.lbl_titulo.setGeometry(QRect(20, 15, 410, 30))
        self.lbl_caratula = QLabel(self.centralwidget)
        self.lbl_caratula.setObjectName(u"lbl_caratula")
        self.lbl_caratula.setGeometry(QRect(20, 55, 410, 180))
        self.lbl_caratula.setFrameShape(QFrame.Box)
        self.lbl_caratula.setAlignment(Qt.AlignCenter)
        self.btn_prev = QPushButton(self.centralwidget)
        self.btn_prev.setObjectName(u"btn_prev")
        self.btn_prev.setGeometry(QRect(20, 255, 78, 34))
        self.btn_play = QPushButton(self.centralwidget)
        self.btn_play.setObjectName(u"btn_play")
        self.btn_play.setGeometry(QRect(104, 255, 84, 34))
        self.btn_pause = QPushButton(self.centralwidget)
        self.btn_pause.setObjectName(u"btn_pause")
        self.btn_pause.setGeometry(QRect(194, 255, 78, 34))
        self.btn_stop = QPushButton(self.centralwidget)
        self.btn_stop.setObjectName(u"btn_stop")
        self.btn_stop.setGeometry(QRect(278, 255, 78, 34))
        self.btn_next = QPushButton(self.centralwidget)
        self.btn_next.setObjectName(u"btn_next")
        self.btn_next.setGeometry(QRect(362, 255, 68, 34))
        self.lbl_volumen = QLabel(self.centralwidget)
        self.lbl_volumen.setObjectName(u"lbl_volumen")
        self.lbl_volumen.setGeometry(QRect(20, 308, 105, 22))
        self.slider_volumen = QSlider(self.centralwidget)
        self.slider_volumen.setObjectName(u"slider_volumen")
        self.slider_volumen.setGeometry(QRect(130, 308, 300, 22))
        self.slider_volumen.setMinimum(0)
        self.slider_volumen.setMaximum(100)
        self.slider_volumen.setValue(70)
        self.slider_volumen.setOrientation(Qt.Horizontal)
        self.lbl_biblioteca = QLabel(self.centralwidget)
        self.lbl_biblioteca.setObjectName(u"lbl_biblioteca")
        self.lbl_biblioteca.setGeometry(QRect(450, 15, 270, 22))
        self.lista_canciones = QListWidget(self.centralwidget)
        self.lista_canciones.setObjectName(u"lista_canciones")
        self.lista_canciones.setGeometry(QRect(450, 40, 270, 155))
        self.txt_nueva_playlist = QLineEdit(self.centralwidget)
        self.txt_nueva_playlist.setObjectName(u"txt_nueva_playlist")
        self.txt_nueva_playlist.setGeometry(QRect(450, 205, 172, 28))
        self.btn_crear_playlist = QPushButton(self.centralwidget)
        self.btn_crear_playlist.setObjectName(u"btn_crear_playlist")
        self.btn_crear_playlist.setGeometry(QRect(628, 205, 92, 28))
        self.lista_playlists = QListWidget(self.centralwidget)
        self.lista_playlists.setObjectName(u"lista_playlists")
        self.lista_playlists.setGeometry(QRect(450, 242, 270, 115))
        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 740, 22))
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"Reproductor de Musica", None))
        self.lbl_titulo.setText(QCoreApplication.translate("MainWindow", u"Cancion: ninguna", None))
        self.lbl_caratula.setText(QCoreApplication.translate("MainWindow", u"Reproductor Musical", None))
        self.btn_prev.setText(QCoreApplication.translate("MainWindow", u"Anterior", None))
        self.btn_play.setText(QCoreApplication.translate("MainWindow", u"Reproducir", None))
        self.btn_pause.setText(QCoreApplication.translate("MainWindow", u"Pausar", None))
        self.btn_stop.setText(QCoreApplication.translate("MainWindow", u"Detener", None))
        self.btn_next.setText(QCoreApplication.translate("MainWindow", u"Siguiente", None))
        self.lbl_volumen.setText(QCoreApplication.translate("MainWindow", u"Volumen: 70%", None))
        self.lbl_biblioteca.setText(QCoreApplication.translate("MainWindow", u"Biblioteca de canciones", None))
        self.txt_nueva_playlist.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Nueva lista...", None))
        self.btn_crear_playlist.setText(QCoreApplication.translate("MainWindow", u"Crear lista", None))
    # retranslateUi