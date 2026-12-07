#!/bin/sh
set -eu

if [ "$#" -ne 1 ] || [ ! -d "$1" ]; then
    echo "Usage: sh install.sh ROOT" >&2
    exit 2
fi
root=$(cd -P -- "$1" && pwd)
source_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

if [ "$root" = / ]; then
    for executable in /usr/bin/startxfce4 /usr/bin/firefox-esr; do
        if [ ! -x "$executable" ]; then
            echo "Missing required executable: $executable" >&2
            exit 1
        fi
    done
fi

base="${root%/}/usr/local/lib/god/xfce-session"
sessions="${root%/}/usr/share/xsessions"
install -d "$base/workspace" "$base/config/autostart" "$sessions"
install -m 755 "$source_dir/start" "$source_dir/open-workspace" "$base/"
for asset in index.html session.css session.js; do
    install -m 644 "$source_dir/../session-preview/$asset" "$base/workspace/$asset"
done
install -m 644 "$source_dir/god-workspace.desktop" "$base/config/autostart/"
install -m 644 "$source_dir/god.desktop" "$sessions/"
