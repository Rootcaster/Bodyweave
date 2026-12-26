#!/bin/bash
# dist/bodyweave -> Bodyweave-x86_64.AppImage. Usage: packaging/appimage.sh appimagetool output.AppImage
set -eu
cd "$(dirname "$0")/.."; d=build/AppDir; id=io.github.rootcaster.Bodyweave
rm -rf "$d"; mkdir -p "$d/usr/lib" "$d/usr/share/metainfo"; cp -r dist/bodyweave "$d/usr/lib/bodyweave"
cp "packaging/$id.desktop" "$d/"; cp packaging/bodyweave.png "$d/$id.png"; ln -s "$id.png" "$d/.DirIcon"; cp "packaging/$id.metainfo.xml" "$d/usr/share/metainfo/$id.appdata.xml"
printf '#!/bin/sh\nexec "$(dirname "$(readlink -f "$0")")/usr/lib/bodyweave/bodyweave" "$@"\n' > "$d/AppRun"; chmod +x "$d/AppRun"
ARCH=x86_64 APPIMAGE_EXTRACT_AND_RUN=1 "$1" --no-appstream "$d" "$2"
