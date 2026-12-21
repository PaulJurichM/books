#!/usr/bin/env python3
"""Главы «Керемета» из документов проекта → content/32-keremet. Аргументы: папка с текстами, папка с картинками ke-NN.jpg, план иллюстраций."""
import glob, os, re, shutil, sys
SRC, WEB, PLAN = sys.argv[1:4]
OUT = "content/32-keremet"
PARTS = {1: "Часть первая. Обещал", 13: "Часть вторая. Цены", 25: "Часть третья. Крыша", 37: "Часть четвёртая. Отдать"}
caps = {}
for l in open(PLAN, encoding="utf-8"):
    m = re.match(r"\|\s*(\d+)\s*\|(.+)\|([^|]+)\|([^|]+)\|\s*$", l)
    if m: caps[int(m[1])] = m[4].strip()
assert sorted(caps) == list(range(1, 49)), sorted(caps)
n = 0
for f in sorted(glob.glob(f"{SRC}/claude_keremet-[0-9][0-9]-*.md")):
    m = re.search(r"keremet-(\d\d)-(.+)\.md$", f); i, slug = int(m[1]), m[2]
    slug = {32: "kokshaga-1994", 45: "staritsa-1995"}.get(i, slug)  # иначе адреса совпадут с гл. 5 и 31
    t = open(f, encoding="utf-8").read().replace("\r\n", "\n")
    t = re.sub(r"\A(?:# Часть[^\n]*\n+)?", "", t.lstrip())
    h = re.match(r"## Глава (\d+)\. ([^\n]+)\n+", t); assert h and int(h[1]) == i, f
    body = t[h.end():].strip() + "\n"
    assert not re.search(r"^#", body, re.M), f
    head = [f"title: {h[2].strip()}", f"caption: {caps[i]}"] + ([f"part: {PARTS[i]}"] if i in PARTS else [])
    open(f"{OUT}/{i:02d}-{slug}.md", "w", encoding="utf-8").write("---\n" + "\n".join(head) + "\n---\n" + body)
    shutil.copy(f"{WEB}/ke-{i:02d}.jpg", f"{OUT}/images/{slug}.jpg"); n += 1
print("глав:", n)
