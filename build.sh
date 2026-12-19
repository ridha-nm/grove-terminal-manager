#!/bin/zsh
# Build dist/Grove.app (menu bar app). No Xcode project needed.
set -euo pipefail
cd "$(dirname "$0")"
APP=dist/Grove.app
rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources/animals" "$APP/Contents/Resources/backgrounds" "$APP/Contents/Resources/bin"
cp app/Info.plist "$APP/Contents/Info.plist"
cp app/scene.html "$APP/Contents/Resources/scene.html"
cp app/animals/*.json "$APP/Contents/Resources/animals/"
cp app/backgrounds/*.png "$APP/Contents/Resources/backgrounds/"
cp app/icons/menubar.png "$APP/Contents/Resources/menubar.png"
cp app/icons/AppIcon.icns "$APP/Contents/Resources/AppIcon.icns"
cp bin/grove-status "$APP/Contents/Resources/bin/grove-status"
cp hooks/claude-hook.sh "$APP/Contents/Resources/bin/claude-hook.sh"
chmod +x "$APP/Contents/Resources/bin/"*
cp install.sh "$APP/Contents/Resources/install.sh"
chmod +x "$APP/Contents/Resources/install.sh"
swiftc -swift-version 5 -O -parse-as-library \
  -framework SwiftUI -framework AppKit -framework WebKit -framework UserNotifications \
  app/GroveApp.swift -o "$APP/Contents/MacOS/Grove"
codesign --force --sign - "$APP" >/dev/null 2>&1 || true
echo "built $APP"
