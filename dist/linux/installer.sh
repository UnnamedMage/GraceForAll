fpm -s dir -t deb \
  -n graceforall \
  -v 1.2.0 \
  --architecture amd64 \
  --description "GraceForAll system" \
  --maintainer "Izacar Alvarez <zerel.eclipse@gmail.com>" \
  dist/linux/GraceForAll=/opt/GraceForAll/GraceForAll \
  dist/linux/graceforall.desktop=/usr/share/applications/graceforall.desktop \
  assets/icons/graceforall.png=/usr/share/icons/hicolor/256x256/apps/graceforall.png \
  dist/defaults/backgrounds/=/usr/share/GraceForAll/backgrounds \
  dist/defaults/databases/verses.db=/usr/share/GraceForAll/databases/verses.db \
  dist/defaults/databases/verses.db=/opt/GraceForAll/databases/verses.db
