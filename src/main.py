"""Archivo de arranque del programa"""

from src.common import PlatformPaths
from src import resources_rc

__all__ = ["resources_rc"]
PROJECT = "GraceForAll"
INSTANCE = PlatformPaths(PROJECT)


if __name__ == "__main__":
    from src.ui.app import App

    graceforall = App(PROJECT)
