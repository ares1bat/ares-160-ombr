#!/usr/bin/env python3
"""Build vakansii.html and vacancies.json for the static GitHub Pages site.

The page is generated, not assembled in the browser: every position is real
HTML, so crawlers and agents see it without JavaScript. GitHub Pages publishes
the committed files as-is; run this script after editing the public JSON and
commit both outputs.

Source of truth for the published list is vacancies.json at the repo root.
Pass --import PATH to rebuild that file from a fuller export. These fields are
never written, even if the export has them:

* ВОС and тарифний_розряд — staffing codes
* gz_category_name — pay-category prose that names subunit levels

Nothing in the output adds headcounts, locations, personal names, or commanders.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_JSON = ROOT / "vacancies.json"
PAGE = ROOT / "vakansii.html"

SITE = "https://1mb160ombr.army"
PAGE_URL = f"{SITE}/vakansii.html"
ORG_NAME = "1 механізований батальйон «Арес» 160 окремої механізованої бригади Збройних Сил України"
ORG_SHORT = "1 МБ «Арес» 160 ОМБр"
CONTACT_EMAIL = "info@1mb160ombr.army"
CONTACT_PHONE = "+380990641565"
SAME_AS = [
    "https://t.me/Ares160ombr",
    "https://x.com/Ares160ombr",
    "https://www.instagram.com/ares.1bat/",
    "https://www.facebook.com/ares160ombr",
    "https://www.tiktok.com/@ares160ombr",
]
DATE_POSTED = "2026-12-16"
VALID_THROUGH = "2027-03-16"
UPDATED = "2026-12-16"

DROP_FIELDS = ("ВОС", "тарифний_розряд", "gz_category_name")
KEEP_FIELDS = (
    "id",
    "порядок",
    "назва",
    "посада_коротко",
    "напрямок",
    "тип_функції",
    "склад",
    "штатне_звання",
    "рівень_входу",
    "характер_служби",
    "гаряча",
    "теги",
    "gz_base",
    "gz_max_month",
    "gz_once_max",
    "gz_note",
)

PAY_NOTE = "Суми орієнтовні, залежать від умов виконання завдань."
ONCE_LINE = "допомога після укладення першого контракту"
PAY_CAP = 460_000
PAY_BASIS = (
    "Бойові виплати — постанова КМУ №768 від 12.06.2026. "
    "Орієнтовний місячний максимум «до» на сайті не перевищує 460 000 грн: якщо розрахунок базового "
    "грошового забезпечення за наказом МОУ №260 і бойових виплат вищий, показано стелю 460 000 грн. "
    "gz_base — базове грошове забезпечення за місяць, gz_max_month — орієнтовний місячний максимум «до» "
    "(не вище 460 000), gz_once_max — одноразова допомога після укладення першого контракту."
)

APOS = str.maketrans({"'": "", "’": "", "`": "", "ʼ": "", "′": "", "ʹ": "", "´": ""})


def norm(value: str) -> str:
    text = value.lower().translate(APOS).replace("ё", "е")
    chars = []
    for ch in text:
        chars.append(ch if ch.isalnum() or ch.isspace() else " ")
    return " ".join("".join(chars).split())


def money(amount: int) -> str:
    return f"{amount:,}".replace(",", "\u00a0")


def kind_of(character: str) -> str:
    if character in ("бойова", "медична (бойова)"):
        return "бойова"
    return "забезпечення"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def public_position(raw: dict) -> dict:
    missing = [key for key in KEEP_FIELDS if key not in raw]
    if missing:
        raise SystemExit(f"{raw.get('id', '?')}: missing {', '.join(missing)}")
    item = {key: raw[key] for key in KEEP_FIELDS}
    if not re.fullmatch(r"ares-\d{3}", item["id"]):
        raise SystemExit(f"unexpected id {item['id']}")
    if item["гаряча"] not in ("так", "ні"):
        raise SystemExit(f"{item['id']}: unexpected гаряча")
    for key in ("gz_base", "gz_max_month", "gz_once_max", "порядок"):
        if not isinstance(item[key], int):
            raise SystemExit(f"{item['id']}: {key} is not an int")
    if item["gz_max_month"] > PAY_CAP:
        raise SystemExit(f"{item['id']}: gz_max_month {item['gz_max_month']} is above the {PAY_CAP} cap")
    if item["gz_max_month"] < item["gz_base"]:
        raise SystemExit(f"{item['id']}: max below base")
    if item["gz_note"] != "суми орієнтовні, залежать від умов виконання завдань":
        raise SystemExit(f"{item['id']}: unexpected gz_note")
    if not isinstance(item["теги"], list) or not all(isinstance(tag, str) for tag in item["теги"]):
        raise SystemExit(f"{item['id']}: tags must be strings")
    return item


def load_positions(path: Path) -> list[dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = payload["positions"] if isinstance(payload, dict) else payload
    positions = [public_position(row) for row in rows]
    ids = [row["id"] for row in positions]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate position ids")
    orders = [row["порядок"] for row in positions]
    if len(orders) != len(set(orders)):
        raise SystemExit("duplicate priority values")
    positions.sort(key=lambda row: row["порядок"])
    return positions


def write_public_json(positions: list[dict]) -> None:
    payload = {
        "updated": UPDATED,
        "source_note": (
            "Публічний перелік типів відкритих посад 1 МБ «Арес» 160 ОМБр. "
            "Без кількостей місць, локацій, імен, командирів, штатних кодів і опису структури підрозділів."
        ),
        "hiring_organization": ORG_NAME,
        "email": CONTACT_EMAIL,
        "telephone": CONTACT_PHONE,
        "page": PAGE_URL,
        "apply": f"{SITE}/index.html#form",
        "date_posted": DATE_POSTED,
        "valid_through": VALID_THROUGH,
        "pay_note": PAY_NOTE,
        "pay_basis": PAY_BASIS,
        "positions": positions,
    }
    PUBLIC_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def search_blob(row: dict) -> str:
    parts = [
        row["назва"],
        row["посада_коротко"],
        row["напрямок"],
        row["тип_функції"],
        row["склад"],
        row["штатне_звання"],
        row["рівень_входу"],
        row["характер_служби"],
        "гаряча" if row["гаряча"] == "так" else "",
        " ".join(row["теги"]),
    ]
    return norm(" ".join(parts))


def description(row: dict) -> str:
    return (
        f"{row['назва']}. Напрямок: {row['напрямок']}. {row['тип_функції']}. "
        f"Характер служби: {row['характер_служби']}. {row['склад'].capitalize()}, "
        f"штатне звання: {row['штатне_звання']}. Рівень входу: {row['рівень_входу']}. "
        f"Грошове забезпечення: базове {money(row['gz_base'])} грн на місяць, "
        f"орієнтовний максимум до {money(row['gz_max_month'])} грн на місяць, "
        f"одноразово до {money(row['gz_once_max'])} грн — {ONCE_LINE}. "
        f"{PAY_NOTE} {PAY_BASIS}"
    )


def job_posting(row: dict) -> dict:
    url = f"{PAGE_URL}#{row['id']}"
    apply = f"{SITE}/index.html?pos={quote(row['назва'])}#form"
    return {
        "@type": "JobPosting",
        "@id": url,
        "title": row["назва"],
        "description": description(row),
        "datePosted": DATE_POSTED,
        "validThrough": VALID_THROUGH,
        "employmentType": "FULL_TIME",
        "directApply": True,
        "url": url,
        "identifier": {"@type": "PropertyValue", "name": ORG_SHORT, "value": row["id"]},
        "hiringOrganization": {
            "@type": "Organization",
            "@id": f"{SITE}/#organization",
            "name": ORG_NAME,
            "sameAs": SAME_AS,
            "logo": f"{SITE}/assets/img/ares-chevron-640.webp",
            "email": CONTACT_EMAIL,
            "telephone": CONTACT_PHONE,
        },
        "applicantLocationRequirements": {"@type": "Country", "name": "Україна"},
        "baseSalary": {
            "@type": "MonetaryAmount",
            "currency": "UAH",
            "value": {
                "@type": "QuantitativeValue",
                "minValue": row["gz_base"],
                "maxValue": row["gz_max_month"],
                "unitText": "MONTH",
            },
        },
        "applicationContact": {
            "@type": "ContactPoint",
            "url": apply,
            "contactType": "recruiting",
            "email": CONTACT_EMAIL,
            "telephone": CONTACT_PHONE,
        },
    }


def quote(value: str) -> str:
    from urllib.parse import quote as urlquote

    return urlquote(value, safe="")


def article(row: dict) -> str:
    hot = row["гаряча"] == "так"
    kind = kind_of(row["характер_служби"])
    chips = [
        ("hot", "Гаряча") if hot else None,
        ("dir", row["напрямок"]),
        ("rank", row["склад"]),
        ("rank-name", row["штатне_звання"]),
        ("kind", row["характер_служби"]),
    ]
    chip_html = []
    for chip in chips:
        if chip is None:
            continue
        kind_class, label = chip
        css = "badge badge--red" if kind_class == "hot" else "badge"
        chip_html.append(f'<li><span class="{css}">{esc(label)}</span></li>')
    apply = f"index.html?pos={quote(row['назва'])}#form"
    line = (
        f"{row['тип_функції']}. Рівень входу: {row['рівень_входу']}."
    )
    return f"""<article class="job" id="{esc(row['id'])}" data-order="{row['порядок']}" data-pay="{row['gz_max_month']}" data-hot="{'1' if hot else '0'}" data-dir="{esc(row['напрямок'])}" data-rank="{esc(row['склад'])}" data-kind="{esc(kind)}" data-q="{esc(search_blob(row))}">
  <h3 class="job__title"><a href="#{esc(row['id'])}">{esc(row['назва'])}</a></h3>
  <p class="job__pay">до {esc(money(row['gz_max_month']))} <span class="pay-unit">грн/міс</span></p>
  <p class="job__once">одноразово до {esc(money(row['gz_once_max']))} грн — {esc(ONCE_LINE)}</p>
  <ul class="job__chips">{''.join(chip_html)}</ul>
  <p class="job__line">{esc(line)}</p>
  <a class="btn btn--solid" href="{esc(apply)}">Подати заявку <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a>
</article>"""


def options(values: list[str]) -> str:
    return "\n".join(f'<option value="{esc(value)}">{esc(value)}</option>' for value in values)


SPRITE = """<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <symbol id="i-tg" viewBox="0 0 24 24"><path d="M21.4 3.6 2.9 10.8c-1.2.5-1.2 1.6 0 2l4.7 1.5 1.8 5.6c.2.7 1 .9 1.6.4l2.6-2.4 5 3.7c.6.4 1.5.1 1.7-.7l3.1-15c.3-1.2-.8-2-1.9-1.5zM9.6 14.1l8.6-7.7-6.9 9.1-.3 3.2-1.4-4.6z"/></symbol>
  <symbol id="i-social-x" viewBox="0 0 24 24"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-4.714-6.231-5.401 6.231H2.744l7.73-8.835L1.254 2.25H8.08l4.253 5.622L18.244 2.25zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></symbol>
  <symbol id="i-ig" viewBox="0 0 24 24"><rect x="3.2" y="3.2" width="17.6" height="17.6" rx="5"/><circle cx="12" cy="12" r="4.1"/><circle cx="17.35" cy="6.65" r="1.05"/></symbol>
  <symbol id="i-fb" viewBox="0 0 24 24"><path d="M14.2 8.2h2.6V5h-2.6c-2.5 0-4.4 2-4.4 4.5V12H8v3.2h1.8V21h3.3v-5.8h2.7l.5-3.2h-3.2V9.6c0-.8.6-1.4 1.1-1.4z"/></symbol>
  <symbol id="i-tt" viewBox="0 0 24 24"><path d="M14.1 3h2.3c.3 2.3 1.8 4.1 4.1 4.5v2.4c-1.6-.1-3.1-.7-4.3-1.7v6.5A5.7 5.7 0 1 1 9.4 9.1v2.5a3.2 3.2 0 1 0 2.4 3.1V3h2.3z"/></symbol>
  <symbol id="i-shield" viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></symbol>
  <symbol id="i-ban" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9.5"/><path d="m5.3 5.3 13.4 13.4"/></symbol>
  <symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>
  <symbol id="i-msg" viewBox="0 0 24 24"><path d="M21 11.5a8.4 8.4 0 0 1-9 8.4 8.6 8.6 0 0 1-3.8-.9L3 21l1.9-5.2A8.4 8.4 0 0 1 12 3a8.5 8.5 0 0 1 9 8.5z"/></symbol>
  <symbol id="i-menu" viewBox="0 0 24 24"><path d="M3.5 7h17M3.5 12h17M3.5 17h17"/></symbol>
  <symbol id="i-x" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></symbol>
</svg>"""


def render_page(positions: list[dict]) -> str:
    directions = sorted({row["напрямок"] for row in positions}, key=lambda value: value.casefold())
    ranks = ["рядовий склад", "сержантський склад", "офіцерський склад"]
    hot = [row for row in positions if row["гаряча"] == "так"]
    rest = [row for row in positions if row["гаряча"] != "так"]
    graph = [
        {
            "@type": "Organization",
            "@id": f"{SITE}/#organization",
            "name": ORG_NAME,
            "alternateName": ORG_SHORT,
            "url": f"{SITE}/",
            "logo": f"{SITE}/assets/img/ares-chevron-640.webp",
            "email": CONTACT_EMAIL,
            "telephone": CONTACT_PHONE,
            "contactPoint": {
                "@type": "ContactPoint",
                "contactType": "recruiting",
                "email": CONTACT_EMAIL,
                "telephone": CONTACT_PHONE,
                "url": f"{SITE}/index.html#form",
                "availableLanguage": "Ukrainian",
            },
            "sameAs": SAME_AS,
        },
        {
            "@type": "WebPage",
            "@id": PAGE_URL,
            "url": PAGE_URL,
            "name": "Знайти вакансію",
            "inLanguage": "uk",
            "description": "Типи відкритих посад 1 механізованого батальйону «Арес» 160 ОМБр.",
            "isPartOf": {"@type": "WebSite", "name": ORG_SHORT, "url": f"{SITE}/"},
        },
        {
            "@type": "ItemList",
            "name": "Типи відкритих посад",
            "numberOfItems": len(positions),
            "itemListElement": [
                {"@type": "ListItem", "position": row["порядок"], "url": f"{PAGE_URL}#{row['id']}", "name": row["назва"]}
                for row in positions
            ],
        },
        *[job_posting(row) for row in positions],
    ]
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    ld = ld.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    total = len(positions)
    hot_html = "\n".join(article(row) for row in hot)
    rest_html = "\n".join(article(row) for row in rest)
    desc = (
        "Типи відкритих посад 1 механізованого батальйону «Арес» 160 ОМБр: пошук, напрямок, склад і сума «до». "
        "Суми орієнтовні. Без кількостей місць і без локацій служби."
    )
    return f"""<!doctype html>
<html lang="uk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Знайти вакансію · 1 МБ «Арес» 160 ОМБр</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{PAGE_URL}">
<link rel="alternate" type="application/json" href="vacancies.json" title="Типи посад — JSON">
<meta name="theme-color" content="#0A0A0B">
<meta property="og:type" content="website">
<meta property="og:site_name" content="1 МБ «Арес» · 160 ОМБр">
<meta property="og:locale" content="uk_UA">
<meta property="og:title" content="Знайти вакансію · 1 МБ «Арес» 160 ОМБр">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{PAGE_URL}">
<meta property="og:image" content="{SITE}/assets/img/og-ares.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Емблема 1 механізованого батальйону «Арес» 160 ОМБр">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Знайти вакансію · 1 МБ «Арес» 160 ОМБр">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/assets/img/og-ares.png">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="icon" href="assets/img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preload" href="assets/fonts/Oswald.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="assets/css/style.css">
<link rel="stylesheet" href="assets/css/v2.css?v=12">
<link rel="stylesheet" href="assets/css/vakansii.css?v=3">
<!-- Без сторонніх скриптів аналітики/пікселів. -->
</head>
<body>
<a class="skip" href="#job-filters">Перейти до пошуку</a>
{SPRITE}
<div class="protobar">
  <div class="container">
    <span class="protobar__hot">Гаряча лінія МОУ: <a href="tel:1512">1512</a></span>
  </div>
</div>
<header class="header">
  <div class="container header__row">
    <a class="brand" href="index.html#top" aria-label="Арес — на головну">
      <img src="assets/img/ares-chevron-120.webp" alt="Шеврон 1 МБ «Арес»" width="40" height="44">
      <span><span class="brand__name">АРЕС</span><span class="brand__sub">1 МБ · 160 ОМБр ЗСУ</span></span>
    </a>
    <nav class="nav" aria-label="Головне меню">
      <a href="szch.html">Повернення з СЗЧ</a>
      <a href="abroad.html">За кордоном</a>
      <a href="vakansii.html" aria-current="page">Вакансії</a>
      <a href="index.html#resources">Ресурси</a>
      <a href="index.html#about">Про батальйон</a>
      <a href="index.html#stories">Історії</a>
      <a href="index.html#faq">FAQ</a>
      <a href="#footer">Контакти</a>
    </nav>
    <div class="header__actions">
      <a class="icon-btn" href="https://t.me/Ares160ombr" target="_blank" rel="noopener" title="Telegram @Ares160ombr" aria-label="Telegram"><svg class="icon icon--fill"><use href="#i-tg"/></svg></a>
      <a class="btn btn--red btn--sm" href="index.html#form">Повернутися з СЗЧ</a>
      <button class="icon-btn burger" type="button" aria-label="Меню" data-menu-open><svg class="icon"><use href="#i-menu"/></svg></button>
    </div>
  </div>
</header>
<div class="mmenu" id="mmenu" role="dialog" aria-label="Меню">
  <div class="mmenu__top">
    <span class="brand"><img src="assets/img/ares-chevron-120.webp" alt="" width="34" height="37"><span class="brand__name">АРЕС</span></span>
    <button class="icon-btn" type="button" aria-label="Закрити" data-menu-close><svg class="icon"><use href="#i-x"/></svg></button>
  </div>
  <nav>
    <a href="szch.html" data-menu-close>Повернення з СЗЧ</a>
    <a href="abroad.html" data-menu-close>За кордоном</a>
    <a href="vakansii.html" data-menu-close aria-current="page">Вакансії</a>
    <a href="index.html#resources" data-menu-close>Ресурси</a>
    <a href="index.html#about" data-menu-close>Про батальйон</a>
    <a href="index.html#stories" data-menu-close>Історії</a>
    <a href="index.html#faq" data-menu-close>FAQ</a>
    <a href="#footer" data-menu-close>Контакти</a>
  </nav>
  <a class="btn btn--red btn--lg" href="index.html#form" data-menu-close>Повернутися з СЗЧ</a>
</div>
<main id="top">
  <section class="section vak-hero" aria-labelledby="vak-title">
    <div class="container">
      <span class="eyebrow">Рекрутинг</span>
      <h1 class="h2" id="vak-title">Знайти <em>вакансію</em></h1>
      <p class="lead">Типи відкритих посад в 1 механізованому батальйоні «Арес» 160 ОМБр. Заявка → співбесіда → ВЛК → БЗВП 45 днів → посада.</p>
      <p class="note">Питання щодо посад: e-mail <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a> або Telegram <a href="https://t.me/Ares160ombr" target="_blank" rel="noopener">@Ares160ombr</a>. Регістр і апостроф не мають значення. <a href="index.html#vacancies">Шість пропозицій на головній</a>.</p>
    </div>
  </section>
  <section class="section" aria-labelledby="filters-title">
    <div class="container">
      <h2 class="sr-only" id="filters-title">Пошук і фільтри</h2>
      <form class="filters" id="job-filters" role="search" action="vakansii.html" method="get">
        <div class="filters__q">
          <label for="q">Пошук посади</label>
          <input id="q" name="q" type="search" placeholder="Наприклад: бпла, медик, водій" autocomplete="off" enterkeyhint="search">
        </div>
        <div>
          <label for="dir">Напрямок</label>
          <select id="dir" name="dir">
            <option value="">Усі напрямки</option>
            {options(directions)}
          </select>
        </div>
        <div>
          <label for="rank">Склад</label>
          <select id="rank" name="rank">
            <option value="">Усі склади</option>
            {options(ranks)}
          </select>
        </div>
        <div>
          <label for="pay">Сума «до»</label>
          <select id="pay" name="pay">
            <option value="">Будь-яка сума</option>
            <option value="100000">до 100&#160;000 грн/міс</option>
            <option value="300000">до 300&#160;000 грн/міс</option>
            <option value="460000">до 460&#160;000 грн/міс</option>
          </select>
        </div>
        <div>
          <label for="kind">Характер</label>
          <select id="kind" name="kind">
            <option value="">Бойова і забезпечення</option>
            <option value="бойова">Бойова</option>
            <option value="забезпечення">Забезпечення</option>
          </select>
        </div>
        <div>
          <label for="sort">Порядок</label>
          <select id="sort" name="sort">
            <option value="priority">За пріоритетом</option>
            <option value="pay">За сумою «до»</option>
          </select>
        </div>
        <div class="filters__hot">
          <label class="check"><input id="hot" name="hot" type="checkbox" value="1"> Лише гарячі</label>
        </div>
        <div class="filters__actions">
          <button class="btn btn--solid" type="submit">Показати</button>
          <button class="btn btn--ghost" type="reset">Скинути</button>
        </div>
      </form>
      <p class="jobs__count" id="job-count" aria-live="polite">Показано {total} типів посад із {total}</p>
      <p class="jobs__share">Фільтри й пошук записуються в адресу сторінки — це посилання можна надіслати.</p>
      <noscript><p class="note">Без JavaScript видно всі типи посад. Пошук і фільтри працюють, коли скрипти увімкнені; кожна посада все одно є в HTML.</p></noscript>
      <div class="jobs" id="job-list">
        <h2 class="jobs__band" id="hot-band">Гарячі посади</h2>
        {hot_html}
        <h2 class="jobs__band" id="rest-band">Інші типи посад</h2>
        {rest_html}
      </div>
      <div class="jobs__empty" id="job-empty" hidden>
        <p class="jobs__empty-title">За цим запитом типів посад немає.</p>
        <p>Спробуйте інше слово або скиньте фільтри.</p>
        <div class="jobs__suggest">
          <button type="button" data-suggest="бпла">БпЛА</button>
          <button type="button" data-suggest="медик">Медик</button>
          <button type="button" data-suggest="водій">Водій</button>
          <button type="button" data-suggest="стрілець">Стрілець</button>
          <button type="button" data-suggest="зв’язок">Зв’язок</button>
        </div>
      </div>
      <details class="pay-how">
        <summary>Як рахуємо</summary>
        <p>Сума «до … грн/міс» — орієнтовний місячний максимум цієї посади: базове грошове забезпечення за наказом МОУ №260 і бойові виплати за постановою КМУ №768 від 12.06.2026. На сайті цей максимум не перевищує 460&#160;000 грн на місяць: якщо розрахунок вищий, показано стелю 460&#160;000 грн. Рядок «одноразово до …» — допомога після укладення першого контракту. {esc(PAY_NOTE)} Сума залежить від посади, звання й умов виконання завдань. Кількість місць, локації і склад підрозділів тут не публікуються.</p>
      </details>
    </div>
  </section>
</main>
<footer class="footer" id="footer">
  <div class="container">
    <div class="footer__grid">
      <div class="footer__brand">
        <span class="brand"><img src="assets/img/ares-chevron-120.webp" alt="" width="44" height="48"><span><span class="brand__name">АРЕС</span><span class="brand__sub">1 МБ · 160 ОМБр ЗСУ</span></span></span>
        <p>1 механізований батальйон «Арес» 160 окремої механізованої бригади Збройних Сил України.</p>
        <nav class="footer__social" aria-label="Соцмережі проєкту «Арес»">
          <a class="icon-btn" href="https://t.me/Ares160ombr" target="_blank" rel="noopener" title="Telegram @Ares160ombr" aria-label="Telegram"><svg class="icon icon--fill"><use href="#i-tg"/></svg></a>
          <a class="icon-btn" href="https://x.com/Ares160ombr" target="_blank" rel="noopener" title="X @Ares160ombr" aria-label="X"><svg class="icon icon--fill"><use href="#i-social-x"/></svg></a>
          <a class="icon-btn" href="https://www.instagram.com/ares.1bat/" target="_blank" rel="noopener" title="Instagram @ares.1bat" aria-label="Instagram"><svg class="icon"><use href="#i-ig"/></svg></a>
          <a class="icon-btn" href="https://www.facebook.com/ares160ombr" target="_blank" rel="noopener" title="Facebook ares160ombr" aria-label="Facebook"><svg class="icon icon--fill"><use href="#i-fb"/></svg></a>
          <a class="icon-btn" href="https://www.tiktok.com/@ares160ombr" target="_blank" rel="noopener" title="TikTok @ares160ombr" aria-label="TikTok"><svg class="icon icon--fill"><use href="#i-tt"/></svg></a>
        </nav>
      </div>
      <div>
        <h4>Офіційні канали</h4>
        <ul>
          <li>Телефон / WhatsApp: <a href="tel:+380990641565">+380 99 064 15 65</a></li>
          <li>E-mail: <a href="mailto:info@1mb160ombr.army">info@1mb160ombr.army</a></li>
          <li>Telegram: <a href="https://t.me/Ares160ombr" target="_blank" rel="noopener">@Ares160ombr</a></li>
          <li>X: <a href="https://x.com/Ares160ombr" target="_blank" rel="noopener">@Ares160ombr</a></li>
          <li>Instagram: <a href="https://www.instagram.com/ares.1bat/" target="_blank" rel="noopener">@ares.1bat</a></li>
          <li>Facebook: <a href="https://www.facebook.com/ares160ombr" target="_blank" rel="noopener">ares160ombr</a></li>
          <li>TikTok: <a href="https://www.tiktok.com/@ares160ombr" target="_blank" rel="noopener">@ares160ombr</a></li>
        </ul>
      </div>
      <div>
        <h4>Розділи</h4>
        <ul>
          <li><a href="szch.html">Повернення з СЗЧ</a></li>
          <li><a href="abroad.html">За кордоном</a></li>
          <li><a href="index.html#faq-family">Для рідних</a></li>
          <li><a href="vakansii.html" aria-current="page">Вакансії</a></li>
          <li><a href="index.html#resources">Ресурси</a></li>
          <li><a href="index.html#transfer">Переведення</a></li>
          <li><a href="index.html#about">Про батальйон</a></li>
          <li><a href="index.html#faq">Питання та відповіді</a></li>
        </ul>
      </div>
      <div>
        <h4>Гаряча лінія МОУ</h4>
        <div class="footer__hot"><b>1512</b><span>Міністерство оборони</span></div>
        <h4 style="margin-top:28px">Рекрутингові пункти</h4>
        <ul><li>Польща: Люблін, ul. Spokojna 2, 20-074 — рекрутинговий центр Українського легіону <a href="https://legion.army.gov.ua/?utm_source=ares-site&amp;utm_medium=referral&amp;utm_campaign=ares-160&amp;utm_content=vakansii-footer" target="_blank" rel="noopener">[legion.army.gov.ua]</a></li><li>Україна: 1 центр рекрутингу Сухопутних військ ЗСУ — <a href="tel:0800503696">0 800 503 696</a> (безкоштовно), м. Київ, вул. Ольжича, 10а; сторінка 160 ОМБр: <a href="https://lfrecruiting.mil.gov.ua/brigade?id=20" target="_blank" rel="noopener">lfrecruiting.mil.gov.ua/brigade?id=20</a></li></ul>
      </div>
    </div>
    <div class="antifraud">
      <svg class="icon"><use href="#i-ban"/></svg>
      <div><b>Ми ніколи не просимо гроші за повернення чи вступ.</b><p>Користуйтесь лише офіційними каналами зі списку вище.</p></div>
    </div>
    <div class="footer__bottom">
      <span>© 2026 1 МБ «Арес» 160 ОМБр · <a href="privacy.html">Політика конфіденційності</a> · <a href="llms.txt">llms.txt</a></span>
    </div>
  </div>
</footer>
<nav class="mbar" aria-label="Швидкі дії">
  <a href="szch.html"><svg class="icon"><use href="#i-shield"/></svg>З СЗЧ</a>
  <a class="mbar__abroad" href="abroad.html"><svg class="icon"><use href="#i-arrow"/></svg>За кордоном</a>
  <a class="mbar__main" href="index.html#form"><svg class="icon"><use href="#i-msg"/></svg>Заявка</a>
</nav>
<script type="application/ld+json">{ld}</script>
<script src="assets/js/main.js"></script>
<script src="assets/js/vakansii.js"></script>
</body>
</html>
"""


def assert_safe(page: str, positions: list[dict]) -> None:
    lowered = page.casefold()
    for banned in ("noindex", "href=\"#\"", "воc", "тарифний_розряд", "gz_category", "бойові медики взводів", "чернетк", "заглушка", "[уточнити"):
        if banned.casefold() in lowered:
            raise SystemExit(f"refusing to write page: found {banned}")
    # Staffing codes from the source export must not leak as visible tokens.
    if re.search(r"\b\d{6}[АA]\b", page):
        raise SystemExit("refusing to write page: looks like a VOS code")
    if page.count('class="job"') != len(positions):
        raise SystemExit("article count does not match positions")
    if f'"@type":"JobPosting"' not in page:
        raise SystemExit("JSON-LD missing")
    if page.count('"@type":"JobPosting"') != len(positions):
        raise SystemExit("JobPosting count does not match positions")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--import", dest="source", type=Path, help="fuller export to clean into vacancies.json")
    parser.add_argument(
        "--rewrite-json",
        action="store_true",
        help="rewrite vacancies.json page/apply URLs from the current SITE constant",
    )
    args = parser.parse_args(argv)
    source = args.source or PUBLIC_JSON
    if not source.is_file():
        print(f"missing {source}", file=sys.stderr)
        return 1
    positions = load_positions(source)
    if args.source or args.rewrite_json or not PUBLIC_JSON.is_file():
        write_public_json(positions)
    page = render_page(positions)
    assert_safe(page, positions)
    PAGE.write_text(page, encoding="utf-8")
    print(f"wrote {PAGE.name} ({len(positions)} positions) and checked {PUBLIC_JSON.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
