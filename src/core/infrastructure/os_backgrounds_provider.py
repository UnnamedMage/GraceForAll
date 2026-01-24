from ..domain import BackgroundsProvider
from src.common import get_platform_path
import shutil


class OsBackgroundsProvider(BackgroundsProvider):
    def __init__(self):
        self._appdata_path = get_platform_path("appdata")
        self._approot_path = get_platform_path("approot", "defaults")
        self._bg_folder = self._appdata_path / "backgrounds"
        self._default_bg_folder = self._approot_path / "backgrounds"
        self._missing_items = []

    def is_all_avalible(self) -> bool:
        self._missing_items.clear()

        # Si no existe la carpeta del usuario → todo falta
        if not self._bg_folder.exists():
            self._missing_items = list(self._default_bg_folder.iterdir())
            return False

        # Recorremos SOLO los defaults
        for default_bg in self._default_bg_folder.iterdir():
            if not default_bg.is_file():
                continue

            user_bg = self._bg_folder / default_bg.name
            if not user_bg.exists():
                self._missing_items.append(default_bg)

        return len(self._missing_items) == 0

    def import_missing(self):
        if not self._missing_items:
            return

        # Crear carpeta si no existe
        self._bg_folder.mkdir(parents=True, exist_ok=True)

        for missing in self._missing_items:
            destination = self._bg_folder / missing.name
            shutil.copy2(missing, destination)
