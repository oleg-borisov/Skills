"""Compose an ordered marketing gallery from local images and a JSON manifest."""
import argparse
import json
import re
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFilter, ImageFont, ImageOps

DEFAULT_FONT = Path(__file__).resolve().parents[1] / "assets" / "Manrope.ttf"


def font(path, size, weight=700):
    face = ImageFont.truetype(str(path), size)
    try:
        axes = face.get_variation_axes()
        values = [weight if axis["name"] == b"Weight" else axis["default"] for axis in axes]
        face.set_variation_by_axes(values)
    except OSError:
        pass
    return face


def local_asset(base, value):
    relative = Path(value)
    if relative.is_absolute():
        raise ValueError(f"asset path must be relative: {value}")
    path = (base / relative).resolve(strict=True)
    if base not in path.parents or not path.is_file():
        raise ValueError(f"asset must remain inside manifest directory: {value}")
    return path


def as_lines(value):
    return value.splitlines() if isinstance(value, str) else list(value)


def text_block(draw, lines, face_path, size, minimum, weight, top, max_width, center, colors):
    lines = as_lines(lines)
    while size >= minimum:
        face = font(face_path, size, weight)
        if all(face.getlength(line) <= max_width for line in lines):
            break
        size -= 1
    else:
        raise ValueError(f"text does not fit: {lines}")
    step = round(size * 1.15)
    for index, line in enumerate(lines):
        draw.text((center, top + step * index), line, font=face,
                  fill=colors[min(index, len(colors) - 1)], anchor="mt")
    return top + step * len(lines)


def heading(canvas, spec, face_path, label):
    width, height = canvas.size
    draw = ImageDraw.Draw(canvas)
    style = spec.get("heading", {})
    ink, accent = spec["ink"], spec.get("accent", spec["ink"])
    top = round(height * style.get("top", .045))
    max_width = width * style.get("max_width", .90)
    title_size = round(width * style.get("title_size", .118))
    y = text_block(draw, spec["title"], face_path, title_size,
                   round(width * style.get("min_title_size", .065)), 800,
                   top, max_width, width // 2, [ink, accent])
    if spec.get("subtitle"):
        text_block(draw, spec["subtitle"], face_path,
                   round(width * style.get("subtitle_size", .047)),
                   round(width * style.get("min_subtitle_size", .025)), 600,
                   y + round(height * .012), max_width, width // 2, [ink])
    if label:
        face = font(face_path, round(width * .023), 600)
        draw.rounded_rectangle((width * .20, height * .958, width * .80, height * .987),
                               radius=round(width * .02), fill="#FFFFFF")
        draw.text((width // 2, round(height * .9725)), label, fill="#23363A", font=face, anchor="mm")


def background(size, spec):
    width, height = size
    top, bottom = map(ImageColor.getrgb, spec["background"])
    strip = Image.new("RGB", (1, height))
    strip.putdata([tuple(round(a + (b - a) * (y / max(1, height - 1)) ** 1.25)
                         for a, b in zip(top, bottom)) for y in range(height)])
    canvas = strip.resize(size)
    for glow in spec.get("glows", []):
        x, y = glow["center"]
        radius = glow["radius"] * width
        mask = Image.new("L", size)
        ImageDraw.Draw(mask).ellipse((x * width - radius, y * height - radius,
                                       x * width + radius, y * height + radius),
                                      fill=round(255 * glow.get("opacity", .40)))
        mask = mask.filter(ImageFilter.GaussianBlur(radius * .35))
        canvas.paste(glow["color"], (0, 0), mask)
    for arc in spec.get("arcs", []):
        x, y = arc["center"]
        radius = arc["radius"] * width
        overlay = Image.new("RGB", size, arc["color"])
        mask = Image.new("L", size)
        ImageDraw.Draw(mask).arc((x * width-radius, y * height-radius,
                                  x * width+radius, y * height+radius),
                                 arc.get("start", 0), arc.get("end", 360),
                                 fill=round(255 * arc.get("opacity", .32)),
                                 width=max(1, round(width * arc.get("stroke", .004))))
        canvas.paste(overlay, (0, 0), mask)
    return canvas


def framed(image, kind, color=None):
    if kind == "none":
        return image
    if kind not in {"phone", "card"}:
        raise ValueError(f"unknown frame kind: {kind}")
    inner_width, inner_height = image.size
    border = max(1, round(inner_width * (.018 if kind == "phone" else .010)))
    radius = round(inner_width * (.065 if kind == "phone" else .033))
    mask = Image.new("L", image.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, inner_width - 1, inner_height - 1),
                                            radius=radius, fill=255)
    image.putalpha(ImageChops.multiply(image.getchannel("A"), mask))
    outer = Image.new("RGBA", (inner_width + border * 2, inner_height + border * 2))
    ImageDraw.Draw(outer).rounded_rectangle((0, 0, outer.width - 1, outer.height - 1),
        radius=radius + border, fill=color or ("#253437" if kind == "phone" else "#FFFFFF"))
    outer.alpha_composite(image, (border, border))
    return outer


def put_layer(canvas, base, spec):
    path = local_asset(base, spec["image"])
    with Image.open(path) as source:
        image = source.convert("RGBA")
    if "crop" in spec:
        left, top, right, bottom = spec["crop"]
        if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
            raise ValueError(f"invalid normalized crop for {path.name}")
        image = image.crop((round(left * image.width), round(top * image.height),
                            round(right * image.width), round(bottom * image.height)))
    width, height = canvas.size
    requested = round(width * spec["width"])
    if not 0 < requested <= width * 2:
        raise ValueError(f"invalid layer width: {spec['width']}")
    image = image.resize((requested, max(1, round(requested * image.height / image.width))),
                         Image.Resampling.LANCZOS)
    image = framed(image, spec.get("frame", "none"), spec.get("border_color"))
    if spec.get("angle", 0):
        image = image.rotate(spec["angle"], Image.Resampling.BICUBIC, expand=True)
    cx, cy = spec["center"]
    pos = (round(cx * width - image.width / 2), round(cy * height - image.height / 2))
    if spec.get("shadow", True):
        shadow = Image.new("L", canvas.size)
        shadow.paste(image.getchannel("A"), (pos[0], pos[1] + round(width * .021)))
        shadow = shadow.filter(ImageFilter.GaussianBlur(width * .022)).point(
            lambda v: round(v * spec.get("shadow_opacity", .25)))
        canvas.paste(spec.get("shadow_color", "#213638"), (0, 0), shadow)
    canvas.paste(image, pos, image)


def render_frame(base, size, spec, face_path, label):
    canvas = background(size, spec)
    for layer in spec["layers"]:
        put_layer(canvas, base, layer)
    heading(canvas, spec, face_path, label)
    return canvas


def gallery(manifest_path, output):
    manifest_path = Path(manifest_path).resolve(strict=True)
    base = manifest_path.parent
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    width, height = data["size"]
    if not all(isinstance(n, int) and 0 < n <= 8192 for n in (width, height)):
        raise ValueError("invalid canvas size")
    frames = data["frames"]
    names = [spec["name"] for spec in frames]
    if not names or len(set(names)) != len(names) or not all(
        re.fullmatch(r"[a-zA-Z0-9_-]+", n) for n in names
    ):
        raise ValueError("frame names must be distinct nonempty file slugs")
    ext = data.get("format", "png").lower()
    if ext not in {"png", "jpg"}:
        raise ValueError("format must be png or jpg")
    face_path = local_asset(base, data["font"]) if "font" in data else DEFAULT_FONT
    label = data.get("example_label")
    output = Path(output).absolute()
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"output already exists: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        staging = Path(temp) / "gallery"
        final = staging / "final"
        final.mkdir(parents=True)
        paths, thumbnails = [], []
        for index, spec in enumerate(frames, 1):
            image = render_frame(base, (width, height), spec, face_path, label)
            path = final / f"{index:02d}_{spec['name']}.{ext}"
            image.save(path, **({"quality": 95, "subsampling": 0} if ext == "jpg" else {"optimize": True}))
            if data.get("max_bytes") and path.stat().st_size > data["max_bytes"]:
                raise ValueError(f"frame exceeds configured byte limit: {path.name}")
            paths.append(path)
            thumbs = image.resize((324, round(324 * height / width)), Image.Resampling.LANCZOS)
            thumbnails.append(thumbs)
        tw, th = thumbnails[0].size
        columns = min(4, len(thumbnails))
        rows = (len(thumbnails) + columns - 1) // columns
        pad, gap, head = 14, 14, 48 if label else 0
        sheet = Image.new("RGB", (columns * tw + (columns - 1) * gap + 2 * pad,
                                  rows * th + (rows - 1) * gap + 2 * pad + head), "#F1F4F4")
        if label:
            ImageDraw.Draw(sheet).text((pad, pad), label, font=font(face_path, 22, 700), fill="#263D42")
        for index, thumb in enumerate(thumbnails):
            sheet.paste(thumb, (pad + index % columns * (tw + gap),
                                pad + head + index // columns * (th + gap)))
        sheet.save(staging / "contact-sheet.jpg", quality=94, subsampling=0)
        with ZipFile(staging / "gallery.zip", "w", compression=ZIP_DEFLATED) as archive:
            for path in paths:
                item = ZipInfo(path.name)
                item.compress_type = ZIP_DEFLATED
                archive.writestr(item, path.read_bytes())
        staging.rename(output)
    print(f"Rendered {len(frames)} frames: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    gallery(args.manifest, args.output)


if __name__ == "__main__":
    main()