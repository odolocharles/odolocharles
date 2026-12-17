from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path
import math

OUT = Path("assets/project-ecosystems.webp")
IMAGE_DIR = Path("assets/project-images")

WIDTH, HEIGHT = 1200, 360
CARD_W, CARD_H = 340, 235
GAP = 26
FRAMES = 240
DURATION = 100

projects = [
    ("SORABBYNGO OS",
     "Intelligent, secure and spatial computing.",
     "sorabbyngo.jpg", "#36d9ff"),
    ("NOVELA",
     "Connected digital health and healthcare continuity.",
     "novela.jpg", "#42f5bd"),
    ("T13 SYSTEMS",
     "Cybersecurity, digital resilience and intelligent systems.",
     "t13.jpg", "#a58bff"),
    ("S-LANG",
     "A modern language for expressive and reliable software.",
     "slang.jpg", "#ffbd69"),
    ("CHAMEHA",
     "Conversational intelligence. Natural interaction. Context-aware digital experiences.",
     "chameha.jpg", "#ff79bd"),
]

def font(size, bold=False):
    paths = [
        "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

TITLE_FONT = font(25, True)
CARD_FONT = font(19, True)
BODY_FONT = font(14)

def rounded_mask(size, radius):
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size[0]-1, size[1]-1),
        radius=radius, fill=255
    )
    return mask

def make_card(name, description, filename, accent):
    path = IMAGE_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing image: {path}")

    photo = Image.open(path).convert("RGB")

    # Cover crop
    scale = max(CARD_W / photo.width, CARD_H / photo.height)
    photo = photo.resize(
        (int(photo.width * scale), int(photo.height * scale)),
        Image.Resampling.LANCZOS
    )
    left = (photo.width - CARD_W) // 2
    top = (photo.height - CARD_H) // 2
    photo = photo.crop((left, top, left + CARD_W, top + CARD_H))

    # Dark photographic overlay for legibility
    overlay = Image.new("RGBA", photo.size, (4, 13, 27, 105))
    card = Image.alpha_composite(photo.convert("RGBA"), overlay)

    # Darken the lower section
    shade = Image.new("RGBA", card.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for y in range(85, CARD_H):
        alpha = int(20 + 150 * ((y - 85) / (CARD_H - 85)))
        sd.line((0, y, CARD_W, y), fill=(3, 10, 22, alpha))
    card = Image.alpha_composite(card, shade)

    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle(
        (2, 2, CARD_W-3, CARD_H-3),
        radius=18, outline=accent, width=3
    )
    draw.rounded_rectangle(
        (20, 20, 27, 27), radius=3, fill=accent
    )

    draw.text((20, 133), name, font=CARD_FONT, fill="white",
              stroke_width=1, stroke_fill=(0, 0, 0, 100))

    # Wrap description
    words = description.split()
    lines, line = [], ""
    for word in words:
        candidate = (line + " " + word).strip()
        if draw.textlength(candidate, font=BODY_FONT) > CARD_W - 42:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)

    for i, text in enumerate(lines[:3]):
        draw.text((20, 170 + i * 20), text,
                  font=BODY_FONT, fill="#e1eaf7")

    card.putalpha(rounded_mask(card.size, 18))
    return card

cards = [
    make_card(name, desc, filename, color)
    for name, desc, filename, color in projects
]

track_width = len(cards) * (CARD_W + GAP)
track = Image.new(
    "RGBA",
    (track_width, CARD_H),
    (0, 0, 0, 0)
)

for i, card in enumerate(cards):
    track.alpha_composite(card, (i * (CARD_W + GAP), 0))

# Repeat the track exactly to make the loop seamless.
double_track = Image.new(
    "RGBA", (track_width * 2, CARD_H), (0, 0, 0, 0)
)
double_track.alpha_composite(track, (0, 0))
double_track.alpha_composite(track, (track_width, 0))

frames = []

for frame_no in range(FRAMES):
    progress = frame_no / FRAMES
    offset = int(progress * track_width)

    frame = Image.new("RGBA", (WIDTH, HEIGHT), "#071426")
    draw = ImageDraw.Draw(frame)

    # Header
    draw.text((WIDTH // 2, 30), "PROJECT ECOSYSTEMS",
              font=TITLE_FONT, fill="#edf6ff", anchor="mm")
    draw.rounded_rectangle(
        (WIDTH // 2 - 110, 52, WIDTH // 2 + 110, 55),
        radius=2, fill="#55d9ed"
    )

    # Subtle background detail
    for x in range(30, WIDTH, 48):
        draw.point((x, 90), fill="#253952")

    moving = double_track.crop(
        (offset, 0, offset + WIDTH, CARD_H)
    )
    frame.alpha_composite(moving, (0, 82))

    draw.text((WIDTH // 2, 345),
              "IDEAS  •  ENGINEERING  •  INNOVATION",
              font=font(11), fill="#8195b2", anchor="mm")

    frames.append(frame.convert("RGB"))

frames[0].save(
    OUT,
    format="WEBP",
    save_all=True,
    append_images=frames[1:],
    duration=DURATION,
    loop=0,
    quality=86,
    method=6
)

print(f"SUCCESS: Created {OUT}")
print(f"Frames: {FRAMES}")
print(f"Duration: {FRAMES * DURATION / 1000:.2f} seconds per loop")
print(f"File size: {OUT.stat().st_size / 1024:.1f} KB")
