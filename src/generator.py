import io
import json
import math
import os
import re
import textwrap
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1]
PROFILE_PATH = ROOT / "config" / "profile.json"
OUTPUT_PATH = ROOT / "dist" / "profile.gif"
FONT_PATH = ROOT / "assets" / "fonts" / "IBMPlexMono-Regular.ttf"

WIDTH, HEIGHT = 1100, 590
FRAME_COUNT = 24
FRAME_DURATION_MS = 80
SCREEN = (32, 30, 1068, 560)
TEXT = (155, 255, 118, 255)
DIM_TEXT = (105, 192, 83, 255)


def load_font(size):
    if not FONT_PATH.is_file():
        raise FileNotFoundError(f"Bundled font not found: {FONT_PATH}")
    return ImageFont.truetype(str(FONT_PATH), size)


def fetch_github_profile(username):
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", username):
        raise ValueError("config/profile.json: 'github' must be a GitHub username")

    url = f"https://api.github.com/users/{username}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-gif-builder",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        account = json.load(response)
    required = ("login", "avatar_url", "public_repos", "followers", "following")
    missing = [key for key in required if account.get(key) is None]
    if missing:
        raise ValueError(f"GitHub profile response is missing fields: {', '.join(missing)}")
    return account


def fetch_avatar(url):
    request = urllib.request.Request(url, headers={"User-Agent": "profile-gif-builder"})
    with urllib.request.urlopen(request, timeout=30) as response:
        image_data = response.read()
    with Image.open(io.BytesIO(image_data)) as image:
        return image.convert("RGB")


def profile_lines(profile, account):
    details = [
        f'Name: {account.get("name") or account["login"]}',
        f'Repos: {account["public_repos"]}',
        f'Followers: {account["followers"]}',
        f'Following: {account["following"]}',
    ]
    groups = [details]
    for label, key in (("Languages", "language"), ("Skills", "skills")):
        values = profile.get(key, [])
        if values:
            text = f"{label}: {', '.join(str(value) for value in values)}"
            groups.append(textwrap.wrap(text, width=31, subsequent_indent="  "))
    return [group for group in groups if group]


def make_texture():
    texture = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(texture)
    left, top, right, bottom = SCREEN
    for y in range(top + 1, bottom, 4):
        draw.line((left, y, right, y), fill=(0, 12, 0, 75), width=1)
    for y in range(top + 2, bottom, 4):
        for x in range(left + 2, right, 4):
            draw.point((x, y), fill=(150, 255, 130, 23))
    return texture


def make_portrait(avatar, size):
    small_size = (max(1, size[0] // 6), max(1, size[1] // 6))
    portrait = ImageOps.fit(avatar, small_size, method=Image.Resampling.LANCZOS)
    portrait = ImageOps.grayscale(portrait)
    portrait = ImageOps.autocontrast(portrait)
    portrait = ImageOps.invert(portrait)
    portrait = ImageOps.posterize(portrait, 3)
    portrait = ImageOps.colorize(portrait, black="#031606", white="#c2ff9c")
    portrait = portrait.resize(size, Image.Resampling.NEAREST)
    portrait = ImageEnhance.Contrast(portrait).enhance(1.25)
    return portrait.convert("RGBA")


def make_frame(account, portrait, lines, frame_index, font, texture):
    phase = frame_index / FRAME_COUNT
    image = Image.new("RGBA", (WIDTH, HEIGHT), (1, 4, 2, 255))
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (10, 10, WIDTH - 10, HEIGHT - 10),
        radius=28,
        fill=(7, 11, 6, 255),
        outline=(38, 51, 34, 255),
        width=4,
    )
    draw.rounded_rectangle(
        SCREEN,
        radius=18,
        fill=(3, 18, 5, 255),
        outline=(18, 39, 15, 255),
        width=3,
    )

    screen_glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(screen_glow)
    glow_draw.ellipse((70, 30, 1010, 570), fill=(25, 115, 27, 30))
    image = Image.alpha_composite(image, screen_glow.filter(ImageFilter.GaussianBlur(80)))
    image.alpha_composite(portrait, (50, 54))
    draw = ImageDraw.Draw(image)

    portrait_bounds = (50, 54, 640, 494)
    draw.rectangle(portrait_bounds, outline=(43, 82, 37, 255), width=2)
    draw.line((660, 54, 660, 534), fill=(23, 55, 22, 255), width=2)

    text_layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    text_draw = ImageDraw.Draw(text_layer)
    text_x, text_y, line_height = 690, 54, 35
    for group_index, group in enumerate(lines):
        if group_index:
            text_y += 16
        for line_index, line in enumerate(group):
            color = TEXT if group_index == 0 and line_index == 0 else DIM_TEXT
            text_draw.text((text_x, text_y), line, font=font, fill=color)
            text_y += line_height
    text_glow = text_layer.filter(ImageFilter.GaussianBlur(7))
    image = Image.alpha_composite(image, text_glow)
    image = Image.alpha_composite(image, text_layer)
    draw = ImageDraw.Draw(image)

    bar_x, bar_y = 706, 374
    colors = [
        (246, 190, 63),
        (79, 235, 119),
        (172, 245, 103),
        (56, 225, 144),
        (236, 145, 105),
        (73, 239, 112),
        (197, 250, 130),
    ]
    shift = int(phase * len(colors))
    for row in range(2):
        for column in range(len(colors)):
            color = colors[(column + shift) % len(colors)]
            brightness = 0.72 if (column + row + frame_index // 5) % 4 == 0 else 1
            color = tuple(int(channel * brightness) for channel in color)
            x = bar_x + column * 43
            y = bar_y + row * 22
            draw.rectangle((x, y, x + 39, y + 17), fill=(*color, 210))

    prompt = f'{account["login"]}@github:~$'
    draw.rounded_rectangle((50, 506, 640, 550), radius=4, fill=(3, 14, 4, 255))
    draw.text((50, 514), prompt, font=font, fill=TEXT)
    cursor_x = 50 + int(draw.textlength(prompt, font=font)) + 9
    if frame_index % 10 < 6:
        draw.rectangle((cursor_x, 516, cursor_x + 14, 538), fill=TEXT)

    scan_y = SCREEN[1] + int((0.5 - 0.5 * math.cos(phase * math.tau)) * (SCREEN[3] - SCREEN[1]))
    band = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    band_draw = ImageDraw.Draw(band)
    band_draw.rectangle((SCREEN[0], scan_y - 4, SCREEN[2], scan_y + 4), fill=(143, 255, 105, 18))
    image = Image.alpha_composite(image, band)
    return Image.alpha_composite(image, texture).convert("RGB")


def main():
    with PROFILE_PATH.open(encoding="utf-8") as profile_file:
        profile = json.load(profile_file)
    required = ("github",)
    missing = [key for key in required if not profile.get(key)]
    if missing:
        raise ValueError(f"config/profile.json is missing required fields: {', '.join(missing)}")

    account = fetch_github_profile(profile["github"])
    avatar = fetch_avatar(account["avatar_url"])
    portrait = make_portrait(avatar, (590, 440))
    lines = profile_lines(profile, account)
    font = load_font(20)
    texture = make_texture()
    frames = [
        make_frame(account, portrait, lines, frame_index, font, texture)
        for frame_index in range(FRAME_COUNT)
    ]

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    palette = frames[0].quantize(colors=96, method=Image.Quantize.MEDIANCUT)
    gif_frames = [
        frame.quantize(palette=palette, dither=Image.Dither.NONE)
        for frame in frames
    ]
    gif_frames[0].save(
        OUTPUT_PATH,
        save_all=True,
        append_images=gif_frames[1:],
        duration=FRAME_DURATION_MS,
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(f"Generated {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
