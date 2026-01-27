from PySide6.QtWidgets import QGraphicsPixmapItem
from PySide6.QtCore import Qt, Signal, QObject
from PySide6.QtGui import QPixmap, QImageReader, QImage
from typing import Literal
import cv2


class Signals(QObject):
    loaded = Signal()


class PImage(QGraphicsPixmapItem):
    def __init__(self, parent):
        QGraphicsPixmapItem.__init__(self)
        self.aspect_ratio = Qt.KeepAspectRatio
        self.image = None
        self.parent = parent
        self.signals = Signals()

    def set_aspect_ratio_mode(self, value: Literal["keep", "ignore", "expand"]):
        if value == "keep":
            self.aspect_ratio = Qt.KeepAspectRatio
        elif value == "ignore":
            self.aspect_ratio = Qt.IgnoreAspectRatio
        elif value == "expand":
            self.aspect_ratio = Qt.KeepAspectRatioByExpanding

    def set_source(self, source: str):
        reader = QImageReader(source)
        image = reader.read()
        self.image = QPixmap.fromImage(image)

        self._set_pixmap()
        self.signals.loaded.emit()

    def set_source_lp(self, source: str):
        try:
            cap = cv2.VideoCapture(source)
            ret, frame = cap.read()
            if ret:
                # Convertir frame de OpenCV a QPixmap
                height, width, channel = frame.shape
                bytes_per_line = 3 * width
                q_img = QImage(
                    frame.data, width, height, bytes_per_line, QImage.Format_RGB888
                ).rgbSwapped()
                self.image = QPixmap.fromImage(q_img)
            cap.release()
        except Exception:
            self.image = QPixmap(":/icons/video_icon.png")

        self._set_pixmap()
        self.signals.loaded.emit()

    def _set_pixmap(self):
        if not self.image or self.image.isNull():
            return

        if self.parent:
            pixmap = self.image.scaled(
                self.parent.width(),
                self.parent.height(),
                self.aspect_ratio,
                Qt.SmoothTransformation,
            )
            x = (self.parent.width() - pixmap.width()) // 2
            y = (self.parent.height() - pixmap.height()) // 2

            self.setPos(x, y)
            self.setPixmap(pixmap)

    def update(self):
        self._set_pixmap()

    def setVisible(self, visible):
        super().setVisible(visible)
