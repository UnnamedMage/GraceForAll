fpm -s dir -t deb \
  -n graceforall \
  -v 1.2.0 \
  --architecture amd64 \
  --description "GraceForAll system" \
  --maintainer "Izacar Alvarez <zerel.eclipse@gmail.com>" \
  --deb-user root \
  --deb-group root \
  --after-install dist/linux/postinst.sh \
  dist/linux/GraceForAll=/opt/GraceForAll/GraceForAll \
  dist/linux/graceforall.desktop=/usr/share/applications/graceforall.desktop \
  assets/icons/graceforall.png=/usr/share/icons/hicolor/256x256/apps/graceforall.png \
  dist/defaults/=/opt/GraceForAll/defaults