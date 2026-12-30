#!/usr/bin/python3
# Проверка разбора файловых систем: всё, что программа считает свободным,
# забивается мусором (это хуже, чем TRIM), после чего файлы и сама файловая
# система должны остаться целыми.
#   zap.py ../iodd-trim-cli ОБРАЗ [zap]
#   без zap: только посчитать; печатает «ФС свободно участков»
import importlib.machinery
import importlib.util
import os
import sys

sys.dont_write_bytecode = True
ld = importlib.machinery.SourceFileLoader("cli", sys.argv[1])
C = importlib.util.module_from_spec(importlib.util.spec_from_loader("cli", ld))
ld.exec_module(C)
d = C.Disk(sys.argv[2])
try:
    fs, ext, free = C.free_space(d, 0, d.size)
except C.Fail as e:
    print("FAIL", e)
    sys.exit(1)
print(fs, free, len(ext))
if "zap" in sys.argv:
    with open(sys.argv[2], "r+b") as f:
        for o, n in ext:
            f.seek(o)
            while n:
                k = min(n, 1 << 20)
                f.write(os.urandom(k))
                n -= k
