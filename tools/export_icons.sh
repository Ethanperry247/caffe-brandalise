#!/usr/bin/env bash
# Render PNG/ICO exports from the SVGs (run tools/logo.py first). Needs google-chrome + python3 Pillow.
set -euo pipefail
cd "$(dirname "$0")/.."
CHROME=${CHROME:-google-chrome}
TMP=$(mktemp -d)
render() {  # svg  out.png  width  height
  printf '<html><body style="margin:0;background:transparent"><img src="%s" style="width:%spx;height:%spx;display:block"></body></html>' \
    "file://$PWD/$1" "$3" "$4" > "$TMP/p.html"
  "$CHROME" --headless --disable-gpu --hide-scrollbars --allow-file-access-from-files \
    --default-background-color=00000000 --force-device-scale-factor=1 \
    --window-size="$3,$4" --screenshot="$2" "file://$TMP/p.html" 2>/dev/null
}
size() { python3 -c "import re,sys;s=open(sys.argv[1]).read();w,h=re.search(r'viewBox=\"[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)\"',s).groups();print(round(float(sys.argv[2])),round(float(sys.argv[2])*float(h)/float(w)))" "$1" "$2"; }

render favicon.svg "$TMP/fav256.png" 256 256
python3 -c "from PIL import Image; Image.open('$TMP/fav256.png').save('favicon.ico', sizes=[(16,16),(32,32),(48,48)])"
render brand/logo/app-icon.svg apple-touch-icon.png 180 180
render brand/logo/app-icon.svg icon-192.png 192 192
render brand/logo/app-icon.svg icon-512.png 512 512
for f in mark-pine mark-clay mark-snow mark-ink; do read w h < <(size brand/logo/$f.svg 1024); render brand/logo/$f.svg brand/logo/$f.png $w $h; done
for f in lockup-light-bg lockup-dark-bg wordmark-ink wordmark-snow; do read w h < <(size brand/logo/$f.svg 2400); render brand/logo/$f.svg brand/logo/$f.png $w $h; done
rm -rf "$TMP"
ls -la favicon.ico apple-touch-icon.png icon-192.png icon-512.png brand/logo/*.png
