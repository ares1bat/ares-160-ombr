<p align="center"><img src=".github/banner.png" alt="Сайт «Арес»" width="100%"></p>

<p align="center">
  <a href="https://ares1bat.github.io/ares-160-ombr/"><img alt="Site live" src="https://img.shields.io/badge/site-live-EA9A32?style=for-the-badge&labelColor=0A0602"></a>
  <img alt="Static HTML" src="https://img.shields.io/badge/HTML%2FCSS%2FJS-no%20build-89827D?style=for-the-badge&labelColor=0A0602">
  <img alt="GitHub Pages" src="https://img.shields.io/badge/GitHub%20Pages-main%20%2F%20root-89827D?style=for-the-badge&logo=github&labelColor=0A0602">
  <a href="https://t.me/Ares160ombr"><img alt="Telegram" src="https://img.shields.io/badge/Telegram-@Ares160ombr-BF0201?style=for-the-badge&logo=telegram&logoColor=white&labelColor=0A0602"></a>
</p>

<h3 align="center">🌐 Сайт 1 МБ «Арес» 160 ОМБр · Ares battalion website</h3>
<p align="center">Рекрутинг, законне повернення з СЗЧ і вступ з-за кордону через Український легіон.<br><i>Recruitment, lawful return from AWOL and joining from abroad via the Ukrainian Legion.</i><br>
👉 <a href="https://ares1bat.github.io/ares-160-ombr/"><b>ares1bat.github.io/ares-160-ombr</b></a></p>

---

## Зміст · Contents
- [Сторінки · Pages](#сторінки--pages) · [Скриншоти · Screenshots](#скриншоти--screenshots) · [Запуск локально · Run locally](#запуск-локально--run-locally) · [Структура · Layout](#структура--layout) · [Статус · Status](#статус--status) · [Як долучитися · Contributing](#як-долучитися--contributing)

## Сторінки · Pages
| Сторінка | Зміст |
|---|---|
| [index.html](https://ares1bat.github.io/ares-160-ombr/) | Головна: два шляхи (СЗЧ / з-за кордону), вакансії, про батальйон, ресурси та можливості, історії, FAQ, форма заявки |
| [szch.html](https://ares1bat.github.io/ares-160-ombr/szch.html) | Повернення з СЗЧ: звернення батальйону, страхи → відповіді, 5 кроків, FAQ, анонімна заявка, гаряча лінія МОУ **1512** |
| [abroad.html](https://ares1bat.github.io/ares-160-ombr/abroad.html) | Долучитись з-за кордону (Польща / ЄС): маршрут через Український легіон, вимоги, документи, FAQ, офіційна форма [legion.army.gov.ua](https://legion.army.gov.ua/#join) |

## Скриншоти · Screenshots
<p align="center">
  <img src="_shots/index_desktop.png" alt="Головна, десктоп" width="62%">
  <img src="_shots/v3_mobile.png" alt="Головна, мобільний" width="17%">
  <img src="_shots/szch_mobile.png" alt="СЗЧ, мобільний" width="17%">
</p>

## Запуск локально · Run locally
~~~bash
python3 -m http.server 8765   # у корені репозиторію
# відкрийте http://localhost:8765
~~~
Скриншоти оновлює `python _shots/render.py` (потрібен запущений локальний сервер).

## Структура · Layout
~~~
index.html · szch.html · abroad.html
assets/css/   style.css, v2.css
assets/js/    main.js
assets/fonts/ Oswald, Inter
assets/img/   шеврон, фони
_shots/       скриншоти
~~~

## Статус · Status
- v3 онлайн на GitHub Pages (гілка `main`, корінь).
- Форми — демо: відкривають WhatsApp або пошту з текстом заявки, сервер нічого не зберігає.
- Позначки `[уточнити]` — неперевірені факти, які чекають підтвердження.
- Поки що `noindex`; відкриття для пошуковиків — у [дорожній карті](https://github.com/ares1bat/ares-docs/blob/main/docs/knowledge/roadmap.md).

## Як долучитися · Contributing
Див. [CONTRIBUTING](https://github.com/ares1bat/.github/blob/main/CONTRIBUTING.md) і [SECURITY](https://github.com/ares1bat/.github/blob/main/SECURITY.md). Контакти: ares.1bat@gmail.com · [@Ares160ombr](https://t.me/Ares160ombr).

> Ми ніколи не просимо гроші за повернення чи вступ. Перша розмова — анонімна.

<sub>Частина екосистеми [«Арес»](https://github.com/ares1bat) · база знань — [ares-docs](https://github.com/ares1bat/ares-docs) · бренд — [ares-brand](https://github.com/ares1bat/ares-brand). © Проєкт «Арес», усі права застережено.</sub>
