import os
import sys
import subprocess
from pathlib import Path


def get_desktop_env():
    info = {"system": "unknown", "environment": "unknown"}

    # Detectar system operativo
    if sys.platform.startswith("linux"):
        info["system"] = "linux"

        try:
            desktop_session = os.environ.get("XDG_CURRENT_DESKTOP", "").lower()
            if desktop_session:
                if "kde" in desktop_session:
                    info["environment"] = "kde"
                elif "gnome" in desktop_session:
                    info["environment"] = "gnome"
                elif "xfce" in desktop_session:
                    info["environment"] = "xfce"
                elif "mate" in desktop_session:
                    info["environment"] = "mate"
                elif "cinnamon" in desktop_session:
                    info["environment"] = "cinnamon"
                elif "lxde" in desktop_session:
                    info["environment"] = "lxde"
                elif "lxqt" in desktop_session:
                    info["environment"] = "lxqt"
                elif "budgie" in desktop_session:
                    info["environment"] = "budgie"
                else:
                    info["environment"] = desktop_session

            if info["environment"] == "unknown":
                desktop_session = os.environ.get("DESKTOP_SESSION", "").lower()
                if desktop_session:
                    if "kde" in desktop_session:
                        info["environment"] = "kde"
                    elif "gnome" in desktop_session:
                        info["environment"] = "gnome"
                    elif "xfce" in desktop_session:
                        info["environment"] = "xfce"
                    elif "plasma" in desktop_session:
                        info["environment"] = "kde"
                    else:
                        info["environment"] = desktop_session

            if info["environment"] == "unknown":
                try:
                    # Comando para ver procesos
                    proc = subprocess.run(["ps", "-e"], capture_output=True, text=True)
                    if proc.returncode == 0:
                        output = proc.stdout.lower()
                        if "plasmashell" in output or "kded" in output:
                            info["environment"] = "kde"
                        elif "gnome-shell" in output:
                            info["environment"] = "gnome"
                        elif "xfce4-session" in output or "xfconfd" in output:
                            info["environment"] = "xfce"
                        elif "mate-session" in output:
                            info["environment"] = "mate"
                        elif "cinnamon-session" in output:
                            info["environment"] = "cinnamon"
                except:  # noqa: E722
                    pass

            # Método 4: Verificar archivos de configuración
            if info["environment"] == "unknown":
                config_paths = [Path.home() / ".config", Path("/etc/xdg")]

                for config_path in config_paths:
                    if config_path.exists():
                        for item in config_path.iterdir():
                            if item.is_dir():
                                dir_name = item.name.lower()
                                if "kde" in dir_name or "plasma" in dir_name:
                                    info["environment"] = "kde"
                                    break
                                elif "gnome" in dir_name:
                                    info["environment"] = "gnome"
                                    break
                                elif "xfce" in dir_name:
                                    info["environment"] = "xfce"
                                    break
                    if info["environment"] != "unknown":
                        break

        except Exception:
            info["environment"] = "unknown"

    elif sys.platform == "win32":
        info["system"] = "windows"
        info["environment"] = "windows"

    elif sys.platform == "darwin":
        info["system"] = "macos"
        info["environment"] = "macos"

    return info["environment"]
