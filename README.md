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
- [Сторінки · Pages](#сторінки--pages) · [Скриншоти · Screenshots](#скриншоти--screenshots) · [Запуск локально · Run locally](#запуск-локально--run-locally) · [Перевірки CI · CI](#перевірки-ci--ci) · [Структура · Layout](#структура--layout) · [Статус · Status](#статус--status) · [Як долучитися · Contributing](#як-долучитися--contributing)

## Сторінки · Pages
| Сторінка | Зміст |
|---|---|
| [index.html](https://ares1bat.github.io/ares-160-ombr/) | Головна: три шляхи (СЗЧ / в Україні / з-за кордону), вакансії, про батальйон, ресурси та можливості, історії, FAQ, форма заявки |
| [szch.html](https://ares1bat.github.io/ares-160-ombr/szch.html) | Повернення з СЗЧ: звернення батальйону, страхи → відповіді, 5 кроків, FAQ, анонімна заявка, гаряча лінія МОУ **1512** |
| [abroad.html](https://ares1bat.github.io/ares-160-ombr/abroad.html) | Долучитись перебуваючи за кордоном: маршрут через Український легіон, вимоги, документи, FAQ, офіційна форма [legion.army.gov.ua](https://legion.army.gov.ua/?utm_source=ares-site&utm_medium=referral&utm_campaign=ares-160&utm_content=readme-pages#join) |
| [privacy.html](https://ares1bat.github.io/ares-160-ombr/privacy.html) | Політика конфіденційності: які дані збирає анонімна заявка, куди вони потрапляють, як попросити їх видалити |
| [404.html](https://ares1bat.github.io/ares-160-ombr/404.html) | Сторінка «не знайдено» (`noindex`): посилання на головну, СЗЧ і анонімну заявку. Шляхи абсолютні від `/ares-160-ombr/`, щоб стилі відкривались і з неіснуючої адреси |

## Скриншоти · Screenshots
Внутрішні знімки з папки `_shots/` (зокрема старі PL/EN) прибрано з гілки, яку віддає GitHub Pages. У `.nojekyll` Jekyll вимкнено, тож `exclude` у `_config.yml` їх би не сховав. Файли лишаються в історії git.

## Запуск локально · Run locally
~~~bash
python3 -m http.server 8765   # у корені репозиторію
# відкрийте http://localhost:8765
~~~
Сторінка 404 на GitHub Pages відкривається замість відсутньої адреси. Локальний `http.server` так не робить: щоб перевірити підшляхом проєкту, віддавайте батьківську теку і для неіснуючих URL віддавайте `ares-160-ombr/404.html`.

## Перевірки CI · CI
На pull request і на push у `main` працює [`.github/workflows/site-checks.yml`](.github/workflows/site-checks.yml). Каталог `_shots/` у перевірки не входить.

| Перевірка | Роль |
|---|---|
| `site-checks` | Блокує. HTML ([html-validate](.github/htmlvalidate.json)) і внутрішні посилання та якорі (lychee, offline). Точне ім’я required status check — `site-checks`. |
| `external-links` | Звіт. Зовнішні URL не валять збірку: частина держсайтів віддає 403 ботам (наприклад `lfrecruiting.mil.gov.ua`). |
| `content-guard` | Звіт, поки в job стоїть `continue-on-error: true`. Падає, якщо в HTML є `noindex` (навіть у коментарі), видимі чернетки (`class="tbd"` поза коментарями, `[уточнити`, `заглушка`, `чернетка` і форми на `чернетк…`, `не публікувати`) або `href="#"`. |
| `lighthouse` | Звіт, mobile. Пороги: SEO ≥ 0.9, accessibility ≥ 0.9. |

html-validate іде від пресета recommended. Вимкнені лише правила, які поточні сторінки свідомо не виконують: нижній регістр `<!doctype html>`, кілька inline-стилів, title довший за 70 символів, пробіли в телефонних номерах, `<input>` без `type` (тип і так `text`), мобільне `<nav>` без окремого `aria-label`, пропуск рівня заголовка (h1→h3 у смузі довіри, h2→h4 в підвалі).

Щоб зробити content guard блокуючим: у job `content-guard` змінити `continue-on-error: true` на `false`. Після цього в правилах гілки `main` додати обов’язкову перевірку з точним іменем **`content-guard`**. Блокуюча перевірка, яку варто вимагати вже зараз, має точне ім’я **`site-checks`**.

## Структура · Layout
~~~
index.html · szch.html · abroad.html · privacy.html · 404.html
assets/css/   style.css, v2.css
assets/js/    main.js
assets/fonts/ Oswald, Inter
assets/img/   шеврон, фони
~~~

## Статус · Status
- v3 онлайн на GitHub Pages (гілка `main`, корінь).
- Анонімна заявка (СЗЧ) відкриває WhatsApp +380 99 064 15 65 або поштову програму (лист на ares.1bat@gmail.com) з уже заповненим текстом; надсилає її сам користувач, сайт нічого не зберігає.
- Сайт відкритий для пошуковиків: мета-тег `noindex` знято.
- Підготовлені формулювання внесено на сторінки. Строк відповіді, години контактів, соцмережі, власний домен, підпис фону, відео батальйону й обіцянка щодо завдань після повернення на сайт не виведені.

## Як долучитися · Contributing
Див. [CONTRIBUTING](https://github.com/ares1bat/.github/blob/main/CONTRIBUTING.md) і [SECURITY](https://github.com/ares1bat/.github/blob/main/SECURITY.md). Контакти: ares.1bat@gmail.com · [@Ares160ombr](https://t.me/Ares160ombr).

> Ми ніколи не просимо гроші за повернення чи вступ. Перша розмова — анонімна.

<sub>Частина екосистеми [«Арес»](https://github.com/ares1bat) · база знань — [ares-docs](https://github.com/ares1bat/ares-docs) · бренд — [ares-brand](https://github.com/ares1bat/ares-brand). © Проєкт «Арес», усі права застережено.</sub>

## Зміни

### 14.10.2026
- Прибрано польську та англійську сторінки (`pl/`, `en/`) і перемикач мов UA/PL/EN.
- Напис «Вступ з-за кордону» на головній (кнопка в першому екрані та картка «Два шляхи») замінено на «Долучитись перебуваючи за кордоном».

### 07.12.2026
- Гаряча лінія МОУ: 1519 → 1512 (новий номер діє з 01.12.2026).
- Прибрано плашку «Прототип v2».

### 14.12.2026
- На головній додано розділ «Ресурси та можливості»: польовий посібник (демо-збірка APK v0.3), довідник проєкту і напрями підтримки, які моніторяться; пункт «Ресурси» в меню на всіх сторінках.
- У підвалі: «Неофіційний прототип v2» → «Офіційний сайт v3 · цифрова екосистема».

### 15.12.2026
- Меню (шапка, мобільне меню, нижня панель): «З-за кордону (PL/EU)» / «PL/EU» → «За кордоном»; у підвалі «Вступ з-за кордону» → «За кордоном».
- Прибрано польське формулювання з текстів для аудиторії: заголовок головної («…і служба для українців за кордоном»), текст першого екрана («приймаємо українців з-за кордону»), мітка картки «Два шляхи» («За кордоном»), заголовок, опис, надзаголовок і вступ сторінки abroad.html («Долучитись перебуваючи за кордоном», «Українці за кордоном»).
- Базовий вишкіл — 45 днів; біля цифри «45 днів» на abroad.html прибрано посилання [legion].
- Нова сторінка `privacy.html` — політика конфіденційності; на неї ведуть посилання у згоді форми (головна, СЗЧ) і в підвалі всіх сторінок.
- Підвал: рядок статусу → «Демо-версія сайту».
- Додано OG/Twitter-теги (картинка `assets/img/og-ares.png`) та apple-touch-icon.
- Мобільна головна: обидві кнопки першого екрана видно над нижньою панеллю на екрані 390×844.
- README: уточнено, як працює анонімна заявка (WhatsApp / e-mail).
- Додано `sitemap.xml` (4 сторінки), `robots.txt` (дозвіл для всіх, посилання на sitemap) і `<link rel="canonical">` на кожній сторінці.
- Знято мета-тег `noindex, nofollow` з усіх сторінок: сайт відкритий для пошуковиків.
- На сторінки внесено підготовлені формулювання. Не вставляли строк відповіді, графік контактів, соцмережі, власний домен і обіцянку щодо завдань після повернення; підпис фону і відеоплеєр прибрано, доки немає погоджених матеріалів. Мітки «Після СЗЧ» з карток посад знято.
- CI: блокуюча перевірка `site-checks` (HTML і внутрішні посилання); звіти `external-links`, `content-guard`, `lighthouse`. Див. [Перевірки CI](#перевірки-ci--ci).
- Вихідні посилання на legion.army.gov.ua позначено UTM (`utm_source=ares-site`, `utm_medium=referral`, `utm_campaign=ares-160`); якір `#join` збережено.
- Прибрано порожні `href="#"`, де є існуючий розділ сайту; якщо цілі немає — посилання знято. Три «Детальніше» в картках вакансій-заглушках лишені.
- Додано `404.html` (українською, `noindex`, шляхи від `/ares-160-ombr/`).
- Папку `_shots/` прибрано з гілки Pages. Історія git ці файли ще містить.
- Розділ «Ресурси та можливості»: картки моніторингу («Держава», «Світ», «Гранти», «Партнери») замінено на корисні контакти — гаряча лінія і правнича допомога, переведення через «Армія+», консультація для рідних, служба з-за кордону.
- Перший екран головної: три рівні шляхи — повернення з СЗЧ, долучення в Україні і вступ з-за кордону. Заголовок лишається трьома рядками; третій — «В Україні і з-за кордону.».

## Ліцензія

© 2026 Проєкт «Арес». Усі права застережено. Копіювання, зміна чи використання коду, дизайну, текстів і символіки без письмового дозволу заборонені. Деталі в [LICENSE](LICENSE).
