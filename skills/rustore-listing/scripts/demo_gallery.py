"""Make an entirely fictional walking-route example and render it locally."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw

from compose_gallery import DEFAULT_FONT, font, gallery

W, H = 760, 1440
PAPER, INK, TEAL, MUTE = "#F5F8F1", "#183B3A", "#187D71", "#607775"
CORAL, LIME, LINE = "#E97551", "#E0EDAF", "#D7E3D8"
ROUTE_NAME = "Вдоль реки"
STOPS = ("Сад у воды", "Пешеходный мост", "Смотровая площадка")


def txt(draw, xy, text, size, color=INK, weight=600, anchor="lt"):
    draw.text(xy, text, font=font(DEFAULT_FONT, size, weight), fill=color, anchor=anchor)


def round_rect(draw, box, fill, radius=26, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def header(draw, title, caption):
    txt(draw, (40, 35), "ПРОГУЛКИ · ДЕМО", 22, TEAL, 800)
    txt(draw, (40, 92), title, 51, INK, 800)
    txt(draw, (40, 157), caption, 28, MUTE)


def mapping(variant=0):
    im = Image.new("RGB", (720, 660), "#EAF0DC")
    d = ImageDraw.Draw(im)
    for box, fill in [
        ((24, 28, 273, 212), "#D6E8C3"), ((441, 24, 692, 178), "#E7E1C5"),
        ((28, 370, 238, 618), "#D1E6BC"), ((487, 330, 700, 637), "#DBE7BF"),
        ((295, 175, 471, 400), "#E1E9CA")]:
        round_rect(d, box, fill, 38)
    d.line([(0, 488), (170, 398), (270, 433), (355, 310), (495, 274), (720, 331)],
           fill="#AFDADC", width=104, joint="curve")
    for road in [[(0, 245), (210, 252), (390, 160), (720, 205)],
                 [(0, 595), (280, 565), (452, 555), (720, 584)],
                 [(144, 0), (144, 300), (162, 660)],
                 [(430, 0), (456, 278), (478, 660)],
                 [(600, 0), (612, 300), (595, 660)]]:
        d.line(road, fill="#FFFFFF", width=22, joint="curve")
    rng_points = [(65, 73), (110, 150), (195, 514), (650, 404), (664, 471), (552, 515)]
    for x, y in rng_points:
        d.ellipse((x-18,y-18,x+18,y+18), fill="#B1D0A1")
        d.ellipse((x-7,y+6,x+7,y+25), fill="#91B68E")
    route = ([(99, 502), (165, 450), (250, 457), (318, 353), (423, 304), (456, 275),
              (508, 208), (612, 180)] if variant == 0 else
             [(72, 132), (144, 252), (256, 226), (390, 160), (450, 89), (563, 74)])
    d.line(route, fill="#FFFFFF", width=24, joint="curve")
    d.line(route, fill=CORAL, width=13, joint="curve")
    markers = (route[0], route[3], route[-1]) if variant == 0 else (route[0], route[-1])
    for i, (x, y) in enumerate(markers, 1):
        d.ellipse((x-28, y-28, x+28, y+28), fill="#FFFFFF")
        d.ellipse((x-23, y-23, x+23, y+23), fill=TEAL)
        txt(d, (x, y), str(i), 28, "#FFFFFF", 800, "mm")
    txt(d, (43, 26), "Схема вымышленного маршрута", 20, MUTE, 700)
    return im


def map_panel(screen, xy, size, variant=0):
    image = mapping(variant).resize(size, Image.Resampling.LANCZOS)
    mask = Image.new("L", image.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, image.width-1, image.height-1), radius=28, fill=255)
    screen.paste(image, xy, mask)


def button(draw, box, label):
    round_rect(draw, box, TEAL, 30)
    txt(draw, ((box[0]+box[2])//2, (box[1]+box[3])//2), label, 33, "#FFFFFF", 800, "mm")


def route_screen():
    screen = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(screen)
    header(d, "Маршрут дня", ROUTE_NAME)
    map_panel(screen, (36, 212), (688, 670))
    round_rect(d, (36, 908, 724, 1052), "#FFFFFF")
    txt(d, (64, 931), "4,2 км", 47, INK, 800)
    txt(d, (64, 997), "Длина", 25, MUTE)
    txt(d, (393, 931), "55 мин", 47, INK, 800)
    txt(d, (393, 997), "В пути", 25, MUTE)
    txt(d, (40, 1084), "3 остановки", 37, INK, 800)
    txt(d, (40, 1143), STOPS[0], 29, MUTE)
    button(d, (36, 1288, 724, 1382), "Сохранить маршрут")
    return screen


def plan_screen():
    screen = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(screen)
    header(d, "План прогулки", ROUTE_NAME)
    round_rect(d, (36, 213, 724, 345), LIME)
    txt(d, (64, 239), "4,2 км  ·  55 мин", 38, INK, 800)
    txt(d, (64, 293), "Три места по пути", 26, MUTE)
    for i, (name, time) in enumerate(zip(STOPS, ("0 мин", "20 мин", "45 мин")), 1):
        top = 384 + (i-1)*218
        round_rect(d, (36, top, 724, top+185), "#FFFFFF")
        d.ellipse((58, top+40, 138, top+120), fill=TEAL)
        txt(d, (98, top+80), str(i), 37, "#FFFFFF", 800, "mm")
        txt(d, (166, top+40), name, 32, INK, 800)
        txt(d, (166, top+103), time, 26, MUTE)
        for dy in (-10, 0, 10):
            d.line((660, top+85+dy, 686, top+85+dy), fill=MUTE, width=4)
    button(d, (36, 1100, 724, 1192), "Добавить остановку")
    round_rect(d, (36, 1222, 724, 1314), "#FFFFFF", outline=LINE, width=3)
    txt(d, (380, 1268), "Показать на карте", 32, TEAL, 800, "mm")
    return screen


def history_screen():
    screen = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(screen)
    header(d, "Мои прогулки", "Сохранённые маршруты")
    for index, (name, date, detail) in enumerate(
            ((ROUTE_NAME, "12 мая", "4,2 км · 3 места"),
             ("Через сад", "5 мая", "2,8 км · 2 места"))):
        top = 223 + index * 480
        round_rect(d, (36, top, 724, top+438), "#FFFFFF")
        map_panel(screen, (54, top+18), (652, 257), index)
        txt(d, (64, top+299), name, 36, INK, 800)
        txt(d, (64, top+355), date + " · " + detail, 27, MUTE)
    button(d, (36, 1284, 724, 1378), "Новый маршрут")
    return screen


def result_card():
    screen = Image.new("RGB", (720, 1050), "#EAF4D9")
    d = ImageDraw.Draw(screen)
    txt(d, (40, 38), "МОЯ ПРОГУЛКА", 25, TEAL, 800)
    txt(d, (40, 86), ROUTE_NAME, 58, INK, 800)
    txt(d, (40, 154), "12 мая · 4,2 км · 55 мин", 27, MUTE, 700)
    map_panel(screen, (30, 210), (660, 540))
    for i, name in enumerate(STOPS, 1):
        y = 787 + (i-1)*73
        d.ellipse((42, y, 84, y+42), fill=TEAL)
        txt(d, (63, y+21), str(i), 24, "#FFFFFF", 800, "mm")
        txt(d, (104, y+1), name, 30, INK, 700)
    return screen


def pin():
    im = Image.new("RGBA", (320, 420))
    d = ImageDraw.Draw(im)
    d.polygon([(34, 178), (285, 178), (160, 405)], fill=CORAL)
    d.ellipse((25, 16, 295, 286), fill=CORAL)
    d.ellipse((98, 89, 222, 213), fill="#FDF2DC")
    d.ellipse((129, 120, 191, 182), fill=TEAL)
    return im


def compass():
    im = Image.new("RGBA", (340, 340))
    d = ImageDraw.Draw(im)
    d.ellipse((12, 12, 328, 328), fill="#FFF6DC", outline="#FDFDF5", width=10)
    d.ellipse((38, 38, 302, 302), outline=TEAL, width=6)
    d.polygon([(170, 51), (229, 224), (170, 194), (111, 224)], fill=TEAL)
    d.polygon([(170, 51), (170, 194), (111, 224)], fill="#A4CEBA")
    txt(d, (170, 282), "С", 32, TEAL, 800, "mm")
    return im


def layer(image, center, width, angle=0, frame="none", **extra):
    return {"image": "raw/" + image + ".png", "center": center, "width": width,
            "angle": angle, "frame": frame, **extra}


def scene(name, title, subtitle, colors, layers):
    top, bottom, ink, accent = colors
    return {
        "name": name, "title": title, "subtitle": subtitle,
        "background": [top, bottom], "ink": ink, "accent": accent,
        "glows": [{"center": [.49, .69], "radius": .64, "color": "#FFFFFF", "opacity": .42},
                  {"center": [.91, .36], "radius": .27, "color": "#FFFFFF", "opacity": .30}],
        "arcs": [{"center": [.50, .72], "radius": .67, "color": "#FFFFFF", "opacity": .55},
                 {"center": [.50, .72], "radius": .80, "color": "#FFFFFF", "opacity": .34}],
        "layers": layers,
    }


def demo(output):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    inputs = output / "inputs"
    raw = inputs / "raw"
    raw.mkdir(parents=True)
    for name, image in (("route", route_screen()), ("plan", plan_screen()),
                        ("history", history_screen()), ("result", result_card()),
                        ("pin", pin()), ("compass", compass())):
        image.save(raw / f"{name}.png")

    frames = [
        scene("idea", ["Из идеи", "в прогулку"], "Планируйте путь и сохраняйте его",
              ("#E7F7D8", "#5DB7A5", "#163E39", "#196B5E"), [
                  layer("compass", [.14, .40], .23, -12),
                  layer("route", [.64, .59], .55, -6, "phone"),
                  layer("result", [.40, .715], .57, 5, "card"),
                  layer("pin", [.90, .85], .16, -14),
              ]),
        scene("map", ["Выберите", "свои места"], "Маршрут и остановки на одной карте",
              ("#FFE8C5", "#E88C63", "#432E32", "#A23A37"), [
                  layer("pin", [.87, .36], .21, -15),
                  layer("compass", [.15, .84], .24, 12),
                  layer("route", [.50, .62], .62, 0, "phone"),
              ]),
        scene("plan", ["Все остановки", "по порядку"], "Соберите план до выхода из дома",
              ("#E3E8FF", "#9E9BDB", "#292946", "#544397"), [
                  layer("plan", [.39, .595], .59, 5, "phone"),
                  layer("compass", [.84, .40], .20, -8),
                  layer("plan", [.59, .77], .70, -5, "card", crop=[.045,.26,.955,.66]),
                  layer("pin", [.13,.88], .15, 15),
              ]),
        scene("memories", ["Вернитесь", "к прогулкам"], "Все сохранённые маршруты и карточки",
              ("#F9EFCA", "#D8C6EE", "#482C46", "#80539B"), [
                  layer("history", [.37,.59], .53, 5, "phone"),
                  layer("result", [.64,.71], .56, -4, "card"),
                  layer("compass", [.11,.85], .21, -12),
              ]),
    ]
    manifest = inputs / "manifest.json"
    manifest.write_text(json.dumps({
        "size": [1080, 1920],
        "format": "png",
        "max_bytes": 3_000_000,
        "example_label": "Учебный пример · не для публикации",
        "frames": frames,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    gallery(manifest, output / "gallery")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    demo(args.output)


if __name__ == "__main__":
    main()