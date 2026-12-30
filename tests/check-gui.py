#!/usr/bin/python3
# Проверка окна без экрана и дисков, на подставной iodd-trim-cli.
#   check-gui.py ../iodd-trim [СНИМОК.png]
import importlib.machinery
import importlib.util
import os
import sys
import tempfile
import time

T = tempfile.mkdtemp()
FAKE = r'''#!/usr/bin/python3
import json, select, sys, time
def p(**k): print(json.dumps(k), flush=True)
a = sys.argv[1:]
open(sys.argv[0] + ".args", "a").write(" ".join(a) + "\n")
if a[0] == "list":
    p(disks=[dict(name="sdx", path="/dev/sdx", size=2048408248320, model="External HDD", usb=True,
      bridge="iODD ioddmini", usb_id="04c5:2028", serial="000000001234", iodd=True,
      mounts={"sdx1": ["/run/media/user/iodd"]},
      partitions=[dict(name="sdx1", number=1, start=1048576, size=1737183232000)])])
elif a[0] == "info": p(log="Способ TRIM: не найден"); sys.exit(3)
elif a[0] == "erase":
    if a[a.index("--confirm") + 1] != "1234": p(error="подтверждение не совпало"); sys.exit(1)
    p(ok=True)
else:
    p(log="Раздел sdx1 (1,58 ТБ, NTFS): свободно 700 ГБ, участков 12")
    for i in range(100):
        if select.select([sys.stdin], [], [], 0.02)[0]: p(log="Остановлено."); sys.exit(0)
        p(done=i + 1, total=100)
    p(log="Готово: очищено 700 ГБ."); p(ok=True)
'''
cli = T + "/cli"
with open(cli, "w") as f:
    f.write(FAKE)
os.chmod(cli, 0o755)
os.environ.update(QT_QPA_PLATFORM="offscreen", IODD_TRIM_CLI=cli)
sys.dont_write_bytecode = True
ld = importlib.machinery.SourceFileLoader("gui", sys.argv[1])
G = importlib.util.module_from_spec(importlib.util.spec_from_loader("gui", ld))
ld.exec_module(G)
app = G.QApplication(["iodd-trim"])
w = G.Window()
w.show()
w.ask = lambda *a: True
errs = []
w.warn = errs.append
bad = 0


def ok(c, name):
    global bad
    print("ok:" if c else "FAIL:", name)
    bad |= not c


def wait(until=lambda: False):
    end = time.time() + 20
    while w.busy() and not until() and time.time() < end:
        app.processEvents()
        time.sleep(0.005)
    app.processEvents()


ok(w.disk() and w.disk()["path"] == "/dev/sdx", "единственный iODD выбран сам")
w.b_info.click(); wait()
ok("не пропускает" in w.status.text(), "бокс без TRIM")
w.b_trim.click(); wait(lambda: w.bar.value() > 400)
if len(sys.argv) > 2:
    w.grab().save(sys.argv[2])
ok(w.b_stop.isEnabled() and not w.b_trim.isEnabled(), "кнопки во время работы")
wait()
ok(w.status.text() == "Готово." and w.result, "очистка")
w.b_trim.click(); wait(lambda: w.bar.value() > 100); w.b_stop.click(); wait()
ok("Остановлено." in w.log.toPlainText(), "остановка")
w.ask_key = lambda t: ("0000", True)
w.b_erase.click(); wait()
ok(bool(errs), "стирание с неверным подтверждением")
w.ask_key = lambda t: ("1234", True)
w.b_erase.click(); wait()
ok(w.status.text() == "Готово.", "стирание")
w.ask_key = lambda t: ("1234", False)
n = open(cli + ".args").read().count("erase")
w.b_erase.click(); wait()
ok(open(cli + ".args").read().count("erase") == n, "отмена стирания")
sys.exit(bad)
