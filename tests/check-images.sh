#!/bin/sh -eu
# Проверка разбора файловых систем на образах (для %check, без root):
# «свободное» место забивается мусором, файлы и ФС должны уцелеть.
#   check-images.sh ../iodd-trim-cli
cli="$(readlink -f "$1")"; zap="$(dirname "$(readlink -f "$0")")/zap.py"
export PATH="$PATH:/sbin:/usr/sbin"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT; cd "$T"
mkdir src
python3 -c '
import os
for i in range(40): open(f"src/a{i}","wb").write(os.urandom([100,3000,70000,900000][i%4]+i))'
truncate -s 100M n.img; mkntfs -F -Q -q n.img >/dev/null 2>&1
for f in src/*; do ntfscp -q n.img "$f" "/${f#src/}" >/dev/null 2>&1; done
truncate -s 100M f.img; mkfs.fat -F32 f.img >/dev/null
mcopy -i f.img src/* ::/; mdel -i f.img ::/a3 ::/a11 ::/a19
truncate -s 100M e.img; mkfs.exfat -q e.img >/dev/null
for i in n f e; do python3 "$zap" "$cli" $i.img zap; done
for f in src/*; do
	n="${f#src/}"; ntfscat n.img "/$n" | cmp - "$f"
	case "$n" in a3|a11|a19) ;; *) mtype -i f.img "::/$n" | cmp - "$f" ;; esac
done
fsck.fat -n f.img >/dev/null; fsck.exfat -n e.img >/dev/null; ntfsfix -n n.img >/dev/null
# FAT32 с признаком неправильного отключения: отказ
printf '\001' | dd of=f.img bs=1 seek=65 conv=notrunc 2>/dev/null
if python3 "$zap" "$cli" f.img; then echo "FAIL: dirty FAT32 accepted"; exit 1; fi
echo "images ok"
