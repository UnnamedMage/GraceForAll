from PySide6.QtWidgets import QFrame, QSizePolicy, QApplication, QVBoxLayout, QLabel
from PySide6.QtGui import Qt, QCursor, QFont, QPixmap
from PySide6.QtCore import QEvent, QRect, QPoint, QTimer, QUrl
from PySide6.QtMultimedia import QMediaPlayer, QAudioOutput
from PySide6.QtMultimediaWidgets import QVideoWidget
from ..Component.helpers import create_font
from ...common import get_platform_path
import os

ASSETS = get_platform_path("intern", "assets", "tt_examples")


class TTWidget(QFrame):
    def __init__(self, p_cls):
        QFrame.__init__(self)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.setWindowFlags(Qt.Popup | Qt.FramelessWindowHint)
        self.setObjectName("popup")
        self.p_cls = p_cls
        self.last_screen = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.verify_stay)

        self.title_lbl = None
        self.text_lbl = None
        self.source_container = None
        self._media_player = None

        self.build_ui()

        self.hide()

    def build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        # ----- TITLE -----
        self.title_lbl = QLabel(self)
        self.title_lbl.setObjectName("tt_title")
        self.title_lbl.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.title_lbl.setWordWrap(True)  # título en una sola línea
        self.title_lbl.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)

        # ----- TEXT -----
        self.text_lbl = QLabel(self)
        self.text_lbl.setObjectName("tt_text")
        self.text_lbl.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.text_lbl.setWordWrap(True)  # 🔥 WRAP ACTIVADO
        self.text_lbl.setTextInteractionFlags(Qt.NoTextInteraction)
        self.text_lbl.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)

        # ----- SOURCE -----
        self.source_container = QFrame()
        self.source_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        source_container_layout = QVBoxLayout(self.source_container)
        source_container_layout.setContentsMargins(0, 0, 0, 0)
        source_container_layout.setSpacing(0)

        layout.addWidget(self.title_lbl, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(self.text_lbl, 0, Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(self.source_container)

        # Muy importante:
        self.setLayout(layout)

    # ------- Hay que hacer algo asi para "saber mas", hiperlink, busca ejemplos -------

    def set_source(self, source: str | None):
        layout = self.source_container.layout()

        # ---- detener media previa ----
        if self._media_player:
            self._media_player.stop()
            self._media_player.deleteLater()
            self._media_player = None

        # ---- limpiar contenedor ----
        while layout.count():
            item = layout.takeAt(0)
            w = item.widget()
            if w:
                w.setParent(None)
                w.deleteLater()

        self.source_container.hide()

        if not source:
            return

        path = os.path.join(ASSETS, source)
        if not os.path.exists(path):
            return

        # ---------- IMAGEN ----------
        if source.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".webp")):
            img_lbl = QLabel(self.source_container)
            img_lbl.setAlignment(Qt.AlignCenter)

            pix = QPixmap(path).scaledToWidth(
                self.width() - 10, Qt.SmoothTransformation
            )
            img_lbl.setPixmap(pix)
            img_lbl.setScaledContents(True)

            img_lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

            layout.addWidget(img_lbl)
            self.source_container.show()
            return

        # ---------- VIDEO ----------
        if source.lower().endswith((".mp4", ".avi", ".mkv", ".mov", ".wmv", ".gif")):
            video_widget = QVideoWidget(self.source_container)

            player = QMediaPlayer(self)
            audio = QAudioOutput(self)
            audio.setMuted(True)

            player.setAudioOutput(audio)
            player.setVideoOutput(video_widget)
            player.setSource(QUrl.fromLocalFile(path))
            player.setLoops(QMediaPlayer.Infinite)

            video_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
            video_widget.setMinimumHeight(int((self.width() - 10) * 0.56))

            layout.addWidget(video_widget)
            self.source_container.show()

            player.play()
            self._media_player = player
            return

    def apply_style(self, hook):
        window = hook.context.get("window")
        screen = QApplication.primaryScreen() if window is None else window.screen()

        if self.last_screen == screen:
            return

        self.last_screen = screen
        geometry = screen.geometry()
        width = int(geometry.width() * 0.15)
        self.setFixedWidth(width)

        self.title_lbl.setFixedWidth(width - 12)
        self.text_lbl.setFixedWidth(width - 12)

        font = create_font(self)
        font.setPointSize(int(geometry.height() / 95))
        font.setWeight(QFont.Weight.ExtraBold)
        self.title_lbl.setFont(font)
        font.setPointSize(int(geometry.height() / 95))
        font.setWeight(QFont.Weight.Normal)
        self.text_lbl.setFont(font)

    def show(self, hook):
        self.apply_style(hook)

        title, text, source = hook.props.get("tooltip", ("", "", None))

        self.title_lbl.setText(title)
        self.text_lbl.setText(text)
        self.set_source(source)

        self.adjustSize()

        hook_rect: QRect = hook.geometry()
        hook_pos: QPoint = hook.mapToGlobal(QPoint(0, 0))

        hook_x, hook_y = hook_pos.x(), hook_pos.y()
        hook_w, hook_h = hook_rect.width(), hook_rect.height()

        w, h = self.width(), self.height()

        window = hook.context.get("window")
        screen = QApplication.primaryScreen() if window is None else window.screen()
        available = screen.availableGeometry()

        margin = 5

        # --- Posición por defecto ---
        new_x = hook_x
        new_y = hook_y + hook_h + margin

        # --- Verificar overflow inferior ---
        if new_y + h > available.bottom():
            # mover arriba
            new_y = hook_y - h - margin

        # --- Verificar overflow derecho ---
        if new_x + w > available.right():
            # alinear a la derecha del hook
            new_x = hook_x + hook_w - w

        # --- Seguridad extra (no salirse del screen) ---
        new_x = max(available.left(), new_x)
        new_y = max(available.top(), new_y)

        self.move(new_x, new_y)
        self.timer.start(500)
        return super().show()

    def hide(self):
        self.p_cls.last_hook = None
        self.timer.stop()
        return super().hide()

    def event(self, e):
        if e.type() == QEvent.Leave:
            self.hide()
            return True
        return super().event(e)

    def verify_stay(self):
        pos = self.mapFromGlobal(QCursor.pos())
        if self.rect().contains(pos):
            return

        if self.p_cls.last_hook:
            pos = self.p_cls.last_hook.mapFromGlobal(QCursor.pos())
            if self.p_cls.last_hook.rect().contains(pos):
                return
        self.hide()


class ToolTipService:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self.last_hook = None
            self.widget = TTWidget(self)

    def deploy(self, hook):
        if hook == self.last_hook:
            return
        self.last_hook = hook
        self.widget.show(hook)
