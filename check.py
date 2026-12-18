# Печать Платформы. Вызов (один раз за разговор, оба файла сразу):
#   python3 check.py <выгрузка канона platform> <выгрузка AGENTS>
# Без сети: python3 check.py --seal-file <SEAL.txt> <platform> <agents> (источник печатается).
# Для Architect: python3 check.py --release <выгрузка RELEASE>
import re, sys, hashlib, urllib.request
URL = "https://raw.githubusercontent.com/cheremkhin/platform-seal/main/SEAL.txt"
def norm(t):
    t = t.lstrip("\ufeff").replace("\r", "")
    return "\n".join(l.rstrip() for l in t.split("\n") if l.strip())
def sha(t): return hashlib.sha256(norm(t).encode()).hexdigest()
def commandments(t):
    i = t.index("## Заповеди"); j = t.index("\n", t.index("\n12. ", i) + 1)
    return t[i:j]
def release_sys(t):
    rows = []
    for l in norm(t).split("\n"):
        p = [x.strip() for x in l.split(";")]
        if len(p) > 6 and p[0] == "sys":
            f = {k: v for k, v in (x.split("=", 1) for x in p[4:] if "=" in x)}
            rows.append(" ; ".join([p[2], f.get("current", ""), f.get("sha", ""), f.get("status", "")]))
    return "\n".join(sorted(rows))
a = sys.argv[1:]
src = "публичная печать " + URL
if a[:1] == ["--seal-file"]:
    seal = open(a[1], encoding="utf-8").read(); src = "ЛОКАЛЬНЫЙ ФАЙЛ " + a[1] + " (не публичная ссылка)"; a = a[2:]
else:
    seal = urllib.request.urlopen(URL, timeout=20).read().decode("utf-8")
rows = {p[0].strip(): [x.strip() for x in p] for p in (l.split(";") for l in seal.splitlines() if l.strip() and not l.startswith("#"))}
print("Источник: " + src)
if a[:1] == ["--release"] and len(a) == 2:
    checks = [("release-sys", lambda: release_sys(open(a[1], encoding="utf-8").read()))]
elif len(a) == 2 and not a[0].startswith("-"):
    p = open(a[0], encoding="utf-8").read(); g = open(a[1], encoding="utf-8").read()
    checks = [("platform", lambda: p), ("commandments", lambda: commandments(p)), ("agents", lambda: g)]
else:
    print("Неверный вызов: нужны оба файла — <platform> <agents>. SEAL MISMATCH — стоп"); sys.exit(2)
ok = True
for name, get in checks:
    try: got = sha(get())
    except ValueError: got = "нет раздела"
    good = name in rows and got == rows[name][2]; ok = ok and good
    print(("OK " if good else "MISMATCH ") + name + " " + (rows[name][1] if name in rows else "?") + " " + got[:12])
print(("SEAL OK — работай" if ok else "SEAL MISMATCH — стоп, скажи владельцу") + ("" if src.startswith("публичная") else " (по локальной копии)"))
sys.exit(0 if ok else 1)
