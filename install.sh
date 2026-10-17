#!/usr/bin/env bash
# Installs both themes: for you (~/.local/share/icons), or for every user when run with sudo (/usr/share/icons).
set -euo pipefail
cd "$(dirname "$0")"
if [[ $EUID -eq 0 ]]; then dest=/usr/share/icons; else dest="$HOME/.local/share/icons"; fi
mkdir -p "$dest"
for theme in Classic-pointer Classic-pointer-dark; do
  rm -rf "${dest:?}/$theme"
  cp -r "themes/$theme" "$dest/$theme"
  echo "Installed $theme to $dest"
done
