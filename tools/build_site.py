"""Generate the three static example indexes, sitemap and interactive catalog."""
import hashlib
from html import escape
import json
from pathlib import Path
import re
import sys

from check import DENY, need, read_json
from share_pages import entry_pages
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
BASE = "https://81haroona.github.io/nomvex-skills/"
REPO = "https://github.com/81haroona/nomvex-skills"
LANGS = {"en": "English", "fr": "Français", "ar": "العربية"}
LABELS = {
    "en": ("{} cases for testing AI assistants", "Try this case", "Expected result",
           "Check releases, translations, time budgets and more. Each fictional case links to a skill you can inspect before trying it with tools disabled."),
    "fr": ("{} cas pour tester un assistant IA", "Essayer ce cas", "Résultat attendu",
           "Vérifiez une livraison logicielle, une traduction ou un planning. Chaque cas fictif renvoie à une compétence que vous pouvez examiner avant de la tester avec les outils désactivés."),
    "ar": ("{} مثالًا لاختبار مساعد الذكاء الاصطناعي", "جرّب المثال", "النتيجة المتوقعة",
           "راجع نتائج الإصدارات والترجمة وتخطيط الوقت. لكل مثال افتراضي مهارة تقدر تقرأ تعليماتها وتجرّبها بعد تعطيل أدوات المساعد."),
}


def example_index(lang, catalog):
    head, action, expected, description = LABELS[lang]
    count = str(sum(len(unit["cases"][lang]) for unit in catalog.values()))
    head = head.format(count.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")) if lang == "ar" else count)
    alternates = "".join(f'<link rel="alternate" hreflang="{k}" href="{BASE}examples-{k}.html">\n'
                         for k in LANGS)
    languages = "".join(f'<a lang="{k}" href="examples-{k}.html">{v}</a>'
                        for k, v in LANGS.items() if k != lang)
    sections, links = [], []
    for slug, item in catalog.items():
        name = escape(item["names"][lang])
        links.append(f'<a href="#{slug}">{name}</a>')
        sections.append(f'<section id="{slug}"><h2>{name}</h2>')
        for i, (prompt, answer) in enumerate(item["cases"][lang]):
            url = f"./#{lang}/skills/{slug}/{i}"
            sections.append(
                f'<article><p>{escape(prompt)}</p>'
                f'<details><summary>{expected}</summary><p>{escape(answer)}</p></details>'
                f'<a href="{url}">{action} {i+1}</a></article>')
        sections.append('</section>')
    body = "\n".join(sections)
    direction = "rtl" if lang == "ar" else "ltr"
    return f"""<!doctype html>
<html lang="{lang}" dir="{direction}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'">
<title>{head} · NOMVEX Skills</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{BASE}examples-{lang}.html">
{alternates}<link rel="stylesheet" href="site.css">
<link rel="icon" href="nomvex.svg">
</head>
<body>
<header><div class="wrap bar">
<a class="brand" dir="ltr" href="./#{lang}/skills"><img src="nomvex.svg" alt="" width="34" height="34">NOMVEX <span>Skills</span></a>
<div class="links">{languages}</div>
</div></header>
<main class="wrap guide">
<div class="intro"><h1>{head}</h1><p class="sub">{description}</p></div>
<nav>{''.join(links)}</nav>
{body}
<footer><a href="{REPO}">NOMVEX Skills · GitHub</a><a href="{REPO}/blob/main/SECURITY.md">SECURITY.md</a></footer>
</main>
</body>
</html>
""".encode()


def version_assets(page, resources):
    """Change browser cache keys whenever a local dependency changes."""
    for name, payload in resources.items():
        attr = "src" if name.endswith(".js") else "href"
        key = hashlib.sha256(payload).hexdigest()[:16]
        ref = f'{attr}="{name}'
        if ref not in page:
            continue
        page, count = re.subn(re.escape(ref) + r'(?:\?v=[0-9a-f]+)?"',
                              f'{ref}?v={key}"', page)
        if count != 1:
            raise ValueError(f"Expected one link for {name}")
    return page.encode()


def validate_public_text(value):
    need(isinstance(value, str) and 0 < len(value.strip()) <= 1400, "invalid public text")
    need(not any(unicodedata.category(c).startswith("C") for c in value), "hidden character")
    need(not DENY.search(unicodedata.normalize("NFKC", value)), "unsafe sample pattern")


def build():
    def read(name):
        return read_json(ROOT / "examples" / name)

    cases = {k: read("cases.json" if k == "en" else f"cases.{k}.json") for k in LANGS}
    names = read("names.json")
    if any(set(table) != set(names) for table in cases.values()):
        raise ValueError("Translated skill lists differ")
    digests = {line.split()[1]: line.split()[0] for line in
               (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines()}
    result = {}
    for slug, tests in cases["en"].items():
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError("Invalid skill slug")
        name = f"skills/nomvex-{slug}/SKILL.md"
        text = (ROOT / name).read_bytes()
        if hashlib.sha256(text).hexdigest() != digests[name]:
            raise ValueError(f"Unreviewed skill: {slug}")
        translations = {lang: table[slug] for lang, table in cases.items()}
        for locale, rows in translations.items():
            validate_public_text(names[slug][locale])
            if not names[slug][locale].strip() or len(rows) != len(tests) or not all(
                isinstance(row, list) and len(row) == 2 and
                all(isinstance(s, str) and s.strip() for s in row) for row in rows
            ):
                raise ValueError(f"Check examples for {slug} in {locale}")
            for pair in rows:
                for field in pair:
                    validate_public_text(field)
        result[slug] = {"skill": text.decode(), "cases": translations, "names": names[slug]}
    need(len(digests) == len(result), "digest and catalog counts differ")
    version = read_json(ROOT / ".codex-plugin" / "plugin.json")["version"]
    need(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version), "release version")
    need(all(read_json(ROOT / f".{host}-plugin" / "plugin.json")["version"] == version
             for host in ("claude", "antigravity")), "inconsistent release versions")
    data = json.dumps(result, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    files = {f"examples-{lang}.html": example_index(lang, result) for lang in LANGS}
    template = (OUT / "index.html").read_text(encoding="utf-8")
    files.update(entry_pages(template, result, BASE, REPO))
    files["memory.html"] = (OUT / "memory.html").read_bytes()
    urls = "".join(f"  <url><loc>{BASE}{page}</loc></url>\n" for page in ["", *files])
    files["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                            + urls + '</urlset>\n').encode()
    files["catalog.js"] = ("// Generated by tools/build_site.py\nconst RELEASE = \"v" + version + "\";\nconst CATALOG = " + data + ";\n").encode()
    for icon in ["nomvex.svg", "icon.png"]:
        files[icon] = (ROOT / "assets" / icon).read_bytes()
    resources = {name: (OUT / name).read_bytes() for name in ("app.js", "engine.js", "site.css", "memory.js", "memory.css")}
    resources["catalog.js"] = files["catalog.js"]
    files["index.html"] = (OUT / "index.html").read_bytes()
    for path in [p for p in files if p.endswith(".html")]:
        files[path] = version_assets(files[path].decode(), resources)
    return files


if __name__ == "__main__":
    for name, payload in build().items():
        target = OUT / name
        if "--check" in sys.argv:
            if target.read_bytes() != payload:
                raise SystemExit(f"Regenerate {name}")
        else:
            target.write_bytes(payload)
    print("All localized indexes, catalog, sitemap and icons match their sources.")
