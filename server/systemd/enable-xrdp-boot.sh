#!/bin/sh
# SOURCE BUILD: Opt in to system-level xRDP on a Linux host or mounted image.
set -eu

if [ "$#" -ne 1 ]; then
    printf '%s\n' "Usage: sh $0 TARGET_ROOT" >&2
    exit 2
fi
root=$(cd "$1" && pwd -P)
source_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
destination="${root%/}/etc/systemd/system/god-xrdp.target"

# The distribution units can be disabled. The GOD target pulls them in by name.
for unit in xrdp.service xrdp-sesman.service; do
    state=$(systemctl --root="$root" is-enabled "$unit" 2>/dev/null || :)
    case "$state" in
        enabled|disabled|static|indirect|alias|linked) ;;
        *) printf '%s\n' "Cannot configure $unit in $root (state: ${state:-missing})." >&2; exit 1 ;;
    esac
done

if [ -L "$destination" ] || { [ -e "$destination" ] && ! cmp -s "$source_dir/god-xrdp.target" "$destination"; }; then
    printf '%s\n' "Refusing to overwrite $destination." >&2
    exit 1
fi

if [ ! -e "$destination" ]; then
    install -D -m 0644 "$source_dir/god-xrdp.target" "$destination"
fi
systemctl --root="$root" enable god-xrdp.target
systemctl --root="$root" is-enabled --quiet god-xrdp.target
