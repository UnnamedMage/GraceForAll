from PySide6.QtGui import QFontDatabase
from PySide6.QtCore import QDir


def load_fonts():
    font_dir = QDir(":/fonts")
    for file_name in font_dir.entryList():
        QFontDatabase.addApplicationFont(f":/fonts/{file_name}")
