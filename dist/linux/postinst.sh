#!/bin/sh
set -e

# Carpetas
chmod 755 /opt/GraceForAll
chmod -R 755 /opt/GraceForAll/defaults

# Binario
chmod 755 /opt/GraceForAll/GraceForAll

# Desktop entry
chmod 644 /usr/share/applications/graceforall.desktop

# Icono
chmod 644 /usr/share/icons/hicolor/256x256/apps/graceforall.png

# Refrescar menú
if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database
fi

exit 0