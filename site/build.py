from datetime import date
from html import escape
from itertools import groupby
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
entries = json.loads((ROOT / "chronology.json").read_text(encoding="utf-8"))
months = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split()


def stamp(value):
    day = date.fromisoformat(value)
    return f'<time datetime="{day}">{day.day} {months[day.month - 1]} {day.year}</time>'


def figure(image, caption, prefix=""):
    if not image:
        return ""
    shot = ROOT / "screenshots" / image
    if not shot.is_file():
        raise FileNotFoundError(shot)
    src = escape(f"{prefix}screenshots/{quote(image)}")
    caption = escape(caption)
    return f'<figure class="shot"><img src="{src}" alt="{caption}"><figcaption>{caption}</figcaption></figure>'


def page(title, content, prefix=""):
    nav = (
        '<a href="#idea">Идея</a><a href="#journal">Журнал</a><a href="#results">Итоги</a>'
        if not prefix else '<a href="../index.html#journal">← К журналу</a>'
    )
    return f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Chronos</title>
<link rel="stylesheet" href="{prefix}style.css">
</head>
<body>
<header><div class="wrap"><a class="brand" href="{prefix}index.html">CHRONOS</a><nav aria-label="Навигация">{nav}</nav></div></header>
<main class="wrap">{content}</main>
<footer><div class="wrap"><a href="{prefix}index.html#journal">Все записи</a><a href="{prefix}../index.html">Открыть приложение ↗</a></div></footer>
</body>
</html>
'''


def home():
    stages = []
    for stage, group in groupby(entries, key=lambda entry: entry["stage"]):
        items = []
        for entry in group:
            link = f'journal/{entry["id"]}.html'
            items.append(
                f'<li>{stamp(entry["date"])}<h4><a href="{link}">{escape(entry["title"])} <span aria-hidden="true">↗</span></a></h4>'
                f'<p>{escape(entry["intro"])}</p></li>'
            )
        stages.append(f'<div class="stage"><h3>{escape(stage)}</h3><ol class="entries">{"".join(items)}</ol></div>')
    return f'''
<section class="hero" aria-labelledby="chronos-title">
<div><h1 id="chronos-title">CHRONOS</h1><p>Приложение для учёта времени. Мы сделали его вдвоём.</p>
<div class="actions"><a class="action" href="../index.html">Открыть приложение</a><a href="#journal">Журнал разработки ↓</a></div></div>
{figure(entries[0]["image"], "Главный экран Chronos")}
</section>
<section id="idea"><h2>Идея проекта</h2><div class="section-copy">
<p><strong>Проблема.</strong> Мы часто не знаем, сколько времени тратим на учёбу, работу или отдых. Записывать время вручную неудобно.</p>
<p><strong>Актуальность.</strong> Учёт времени помогает понять, на что уходит день. Для этого хватит браузера.</p>
<p><strong>Цель.</strong> Сделать приложение, в котором можно засечь время занятия и посмотреть результат за день или неделю.</p>
<p><strong>Задачи.</strong> Сделать таймер, историю, категории и статистику. Добавить сохранение данных в браузере, импорт и экспорт. Проверить работу на телефоне.</p>
</div>
<figure class="morning">
<figcaption>Учебный пример · два часа утром</figcaption>
<div class="morning-scale" aria-hidden="true"><span></span><span></span><span></span></div>
<p>09:00 — учёба, 60 мин · 10:00 — отдых, 15 мин · 10:15 — работа, 45 мин</p>
</figure></section>
<section id="features"><h2>Что получилось</h2><dl class="features">
<div><dt>Таймер</dt><dd>Запускает отсчёт для выбранного занятия.</dd></div>
<div><dt>История</dt><dd>Показывает записи за день. Время можно поправить.</dd></div>
<div><dt>Статистика</dt><dd>Показывает распределение времени за день или неделю.</dd></div>
<div><dt>Категории</dt><dd>Позволяют задать название, выбрать цвет.</dd></div>
<div><dt>Импорт</dt><dd>Загружает данные из сохранённой копии.</dd></div>
<div><dt>Экспорт</dt><dd>Выгружает записи с категориями в JSON-файл.</dd></div>
</dl></section>
<section id="journal"><h2>Журнал разработки</h2><p class="section-copy">Даты в журнале показывают примерный порядок работы.</p>{"".join(stages)}</section>
<section id="results"><h2>Итоги</h2><div class="section-copy">
<p>Мы сделали таймер, историю и статистику. Данные сохраняются в браузере. На телефоне поправили дату в истории и порядок блоков на главном экране.</p>
<p>Можно добавить сравнение двух недель.</p>
</div></section>'''


def article(entry):
    paragraphs = "".join(f"<p>{escape(text)}</p>" for text in entry["body"])
    commit = entry["commit"]
    link = f'<p class="story-links"><a href="https://github.com/danil13579/chronos/commit/{commit}">Посмотреть изменения · {commit} ↗</a></p>' if commit else ""
    return f'''
<article>
<div class="story-head">{stamp(entry["date"])}<h1>{escape(entry["title"])}</h1><p class="intro">{escape(entry["intro"])}</p></div>
<div class="story-layout"><div class="story-copy">{paragraphs}</div>
{figure(entry["image"], entry["caption"], "../")}</div>
{figure(entry.get("weekly_image"), "Статистика за неделю", "../")}
{link}
</article>'''


(ROOT / "index.html").write_text(page("Журнал разработки", home()), encoding="utf-8")
(ROOT / "journal").mkdir(exist_ok=True)
for entry in entries:
    (ROOT / "journal" / f'{entry["id"]}.html').write_text(
        page(entry["title"], article(entry), "../"), encoding="utf-8"
    )
