"""Draw the 28 November 2026 world-news front page as a 1024x1024 PNG.

A newspaper front page called THE WORLD TODAY, dated Saturday 28
November 2026. Two large stories sit at the top with small drawn scenes
under them, then 27 short wire items in three columns across seven
regions, 29 stories in all. Everything is drawn with PIL, so the output
is fully deterministic: there is no clock, no random number and no
network anywhere, and PIL writes no time chunk, so running the script
twice produces byte-identical files. Every headline was checked live on
28 November 2026 against Reuters, BBC, CNN, the Associated Press, USA
Today and the Wall Street Journal.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

WIDTH = 1024
HEIGHT = 1024
EDGE = 28
PALETTE = {
    "paper": (248, 244, 233),
    "ink": (22, 26, 40),
    "navy": (18, 36, 68),
    "red": (176, 32, 32),
    "gold": (198, 158, 36),
    "teal": (13, 108, 108),
    "grey": (96, 98, 108),
    "white": (255, 255, 255),
    "green": (18, 118, 58),
    "brown": (118, 72, 22),
    "pale": (224, 228, 238),
    "amber": (242, 196, 58),
    "sea": (38, 92, 140),
    "sky": (150, 196, 228),
    "orange": (232, 116, 24),
    "night": (16, 24, 52),
}
FONT_FOLDER = "/usr/share/fonts/truetype/dejavu/"
SERIF_BOLD = "DejaVuSerif-Bold.ttf"
SERIF_PLAIN = "DejaVuSerif.ttf"
SANS_PLAIN = "DejaVuSans.ttf"
SANS_BOLD = "DejaVuSans-Bold.ttf"

REGION_COLOUR = {
    "MIDDLE EAST": "red",
    "EUROPE": "navy",
    "ASIA": "teal",
    "AMERICAS": "navy",
    "AFRICA": "brown",
    "MARKETS": "green",
    "SPORT": "red",
}

TOP_STORIES = [
    {
        "tag": "MIDDLE EAST  ·  RIYADH",
        "band": "red",
        "head": "Saudi defences intercept Houthi missiles aimed at Riyadh",
        "standfirst": "Houthis claim strikes on the capital's airport and energy sites; the coalition hits back at Houthi targets.",
        "picture": "skyline",
    },
    {
        "tag": "AMERICAS  ·  INDIANA",
        "band": "navy",
        "head": "Biggest US bank failure in two years as regulators close United Fidelity",
        "standfirst": "First Citizens takes over the Evansville bank; the FDIC puts the cost at $1.83 billion.",
        "picture": "bank",
    },
]

# (region, headline) wire items, read column by column, left to right.
WIRE_ITEMS = [
    ("MIDDLE EAST", "US rejects Iran's claims over seized tankers and the USS Abraham Lincoln"),
    ("MIDDLE EAST", "Two Italians killed in Kuwait drone attack; Italy and Kuwait blame Iran"),
    ("MIDDLE EAST", "Kuwait summons Iran's envoy after deadly drone strike"),
    ("MIDDLE EAST", "Gaza strike kills two Doctors Without Borders staff, MSF says"),
    ("MIDDLE EAST", "Netanyahu proposes unity government with rival Eisenkot as PM first"),
    ("EUROPE", "Russia says it downed 1,246 Ukrainian drones overnight; 400 aimed at Moscow"),
    ("EUROPE", "Spain's PM and rivals make final pitch before Sunday snap vote"),
    ("EUROPE", "UK benefits and pension systems offline after DWP cyber attack"),
    ("EUROPE", "Estonia to shut all road crossings with Russia from 1 December"),
    ("EUROPE", "Turkey 'destroyed' pro-opposition TV channel, owner tells BBC"),
    ("ASIA", "Magnitude 6.7 earthquake strikes Russia's Kamchatka Peninsula"),
    ("ASIA", "Taiwan's ruling KMT gains in local elections, winning 10 of 22 races"),
    ("ASIA", "Myanmar strikes on wedding and school kill dozens, BBC reports"),
    ("ASIA", "Afghanistan blast kills 10 students and injures more than 100"),
    ("AMERICAS", "OpenAI counter-sues Apple over alleged theft of trade secrets"),
    ("AMERICAS", "Two American Airlines jets clip wings at Reagan National airport"),
    ("AMERICAS", "Macy's parade returns for 100th year after historic postponement"),
    ("AMERICAS", "Argentina's bid to stop Falklands oil drilling rejected"),
    ("AMERICAS", "Alaska pilot asks Supreme Court over seaplane seized for beer"),
    ("AFRICA", "Niger attack kills 13 National Guard soldiers"),
    ("AFRICA", "Uganda begins experimental Ebola vaccine trial"),
    ("AFRICA", "Kenya cult leader convicted of manslaughter over 123 further deaths"),
    ("MARKETS", "S&P 500 posts best week in over a year, up 5.6% on AI and chip shares"),
    ("MARKETS", "China's chip index surges a record 17.6% after state support pledges"),
    ("MARKETS", "SAP weighs about 10,000 job cuts in AI overhaul"),
    ("SPORT", "Brentford thump Man Utd 4-0 as Pochettino's crisis deepens"),
    ("SPORT", "Longstaff scores twice as Leeds stay in hunt for Europe"),
]


def font(name, size):
    return ImageFont.truetype(FONT_FOLDER + name, size)


def split_lines(draw, text, face, max_width):
    """Break text into the fewest lines that fit inside max_width."""
    words = text.split()
    done = []
    line = ""
    for word in words:
        candidate = (line + " " + word).strip()
        if draw.textlength(candidate, font=face) <= max_width:
            line = candidate
        else:
            if line:
                done.append(line)
            line = word
    if line:
        done.append(line)
    return done


def put_text(draw, x, y, text, face, colour, max_width, gap=None):
    """Draw wrapped text and return the y below its last line."""
    if gap is None:
        gap = face.size + 4
    for line in split_lines(draw, text, face, max_width):
        draw.text((x, y), line, font=face, fill=colour)
        y += gap
    return y


def draw_skyline_picture(draw, x, y, w, h):
    """A night city skyline with an interceptor streak meeting a burst."""
    draw.rectangle([x, y, x + w, y + h], fill=PALETTE["night"])
    for sx, sy in ((0.12, 0.18), (0.30, 0.10), (0.52, 0.22), (0.70, 0.12),
                   (0.86, 0.20), (0.44, 0.06), (0.94, 0.08)):
        draw.ellipse([x + w * sx - 2, y + h * sy - 2,
                      x + w * sx + 2, y + h * sy + 2],
                     fill=PALETTE["white"])
    base = y + h
    skyline = [(0.00, 0.62), (0.10, 0.62), (0.10, 0.45), (0.16, 0.45),
               (0.16, 0.62), (0.24, 0.62), (0.24, 0.38), (0.30, 0.38),
               (0.30, 0.62), (0.40, 0.62), (0.40, 0.50), (0.46, 0.50),
               (0.46, 0.62), (0.58, 0.62), (0.58, 0.42), (0.64, 0.42),
               (0.64, 0.62), (0.74, 0.62), (0.74, 0.52), (0.80, 0.52),
               (0.80, 0.62), (0.90, 0.62), (0.90, 0.46), (0.96, 0.46),
               (0.96, 0.62), (1.00, 0.62)]
    pts = [(x + w * fx, y + h * fy) for fx, fy in skyline]
    pts.append((x + w, base))
    pts.append((x, base))
    draw.polygon(pts, fill=PALETTE["ink"])
    for wx in (0.14, 0.27, 0.43, 0.61, 0.77, 0.93):
        draw.rectangle([x + w * wx, y + h * 0.68,
                        x + w * wx + 5, y + h * 0.72],
                       fill=PALETTE["amber"])
    # Interceptor streak rising to the burst.
    bx, by = x + w * 0.68, y + h * 0.26
    draw.line([x + w * 0.30, y + h * 0.85, bx, by],
              fill=PALETTE["amber"], width=4)
    draw.line([x + w * 0.30, y + h * 0.85, bx, by],
              fill=PALETTE["white"], width=2)
    for radius, colour in ((26, PALETTE["orange"]), (17, PALETTE["amber"]),
                           (9, PALETTE["white"])):
        burst = []
        for k in range(16):
            angle = math.pi * k / 8.0
            rr = radius if k % 2 == 0 else radius * 0.55
            burst.append((bx + rr * math.cos(angle),
                          by + rr * math.sin(angle)))
        draw.polygon(burst, fill=colour)


def draw_bank_picture(draw, x, y, w, h):
    """A classical bank front with columns, steps and a CLOSED sign."""
    draw.rectangle([x, y, x + w, y + h], fill=(216, 228, 240))
    top = y + h * 0.10
    draw.polygon([(x + w * 0.15, top + h * 0.22),
                  (x + w * 0.50, top),
                  (x + w * 0.85, top + h * 0.22)],
                 fill=PALETTE["navy"])
    draw.rectangle([x + w * 0.13, top + h * 0.22, x + w * 0.87,
                    top + h * 0.30], fill=PALETTE["navy"])
    for i in range(4):
        cx = x + w * (0.22 + i * 0.18)
        draw.rectangle([cx, top + h * 0.30, cx + 14, top + h * 0.78],
                       fill=PALETTE["white"],
                       outline=PALETTE["ink"], width=1)
        draw.rectangle([cx - 4, top + h * 0.30, cx + 18, top + h * 0.34],
                       fill=PALETTE["white"],
                       outline=PALETTE["ink"], width=1)
        draw.rectangle([cx - 4, top + h * 0.74, cx + 18, top + h * 0.78],
                       fill=PALETTE["white"],
                       outline=PALETTE["ink"], width=1)
    draw.rectangle([x + w * 0.38, top + h * 0.44, x + w * 0.62,
                    top + h * 0.78], fill=PALETTE["ink"])
    sign = font(SANS_BOLD, 15)
    label = "CLOSED"
    sw = draw.textlength(label, font=sign)
    draw.rectangle([x + (w - sw) / 2 - 8, top + h * 0.52,
                    x + (w + sw) / 2 + 8, top + h * 0.52 + 22],
                   fill=PALETTE["red"])
    draw.text((x + (w - sw) / 2, top + h * 0.52 + 3), label, font=sign,
              fill=PALETTE["white"])
    for i in range(3):
        sy = top + h * (0.82 + i * 0.05)
        draw.rectangle([x + w * 0.10, sy, x + w * 0.90, sy + 5],
                       fill=PALETTE["grey"])


def render_page():
    page = Image.new("RGB", (WIDTH, HEIGHT), PALETTE["paper"])
    draw = ImageDraw.Draw(page)

    # Masthead.
    title_font = font(SERIF_BOLD, 60)
    title = "THE WORLD TODAY"
    tw = draw.textlength(title, font=title_font)
    draw.text(((WIDTH - tw) / 2, 18), title, font=title_font,
              fill=PALETTE["ink"])
    draw.rectangle([EDGE, 92, WIDTH - EDGE, 95], fill=PALETTE["ink"])
    draw.rectangle([EDGE, 98, WIDTH - EDGE, 99], fill=PALETTE["ink"])
    dateline_font = font(SANS_BOLD, 21)
    dateline = "SATURDAY 28 NOVEMBER 2026  ·  29 STORIES  ·  7 REGIONS"
    dw = draw.textlength(dateline, font=dateline_font)
    draw.text(((WIDTH - dw) / 2, 104), dateline, font=dateline_font,
              fill=PALETTE["red"])

    # Two hero stories.
    hero_top = 136
    hero_height = 272
    panel_w = (WIDTH - 2 * EDGE - 16) // 2
    for i, story in enumerate(TOP_STORIES):
        px = EDGE + i * (panel_w + 16)
        draw.rectangle([px, hero_top, px + panel_w, hero_top + hero_height],
                       fill=PALETTE["white"],
                       outline=PALETTE["ink"], width=2)
        draw.rectangle([px, hero_top, px + panel_w, hero_top + 34],
                       fill=PALETTE[story["band"]])
        kicker_font = font(SANS_BOLD, 17)
        draw.text((px + 12, hero_top + 8), story["tag"], font=kicker_font,
                  fill=PALETTE["white"])
        head_font = font(SERIF_BOLD, 28)
        y = put_text(draw, px + 12, hero_top + 46, story["head"], head_font,
                     PALETTE["ink"], panel_w - 24, gap=34)
        deck_font = font(SANS_PLAIN, 16)
        y = put_text(draw, px + 12, y + 6, story["standfirst"], deck_font,
                     PALETTE["grey"], panel_w - 24, gap=21)
        art_top = y + 6
        art_h = hero_top + hero_height - 8 - art_top
        if story["picture"] == "skyline":
            draw_skyline_picture(draw, px + 12, art_top, panel_w - 24, art_h)
        else:
            draw_bank_picture(draw, px + 12, art_top, panel_w - 24, art_h)

    # Wire section.
    wire_top = hero_top + hero_height + 18
    section_font = font(SANS_BOLD, 19)
    draw.text((EDGE, wire_top), "THE WIRE", font=section_font,
              fill=PALETTE["ink"])
    draw.rectangle([EDGE + 110, wire_top + 10, WIDTH - EDGE, wire_top + 12],
                   fill=PALETTE["gold"])
    col_w = (WIDTH - 2 * EDGE - 32) // 3
    first_row = wire_top + 30
    per_column = 9
    tag_font = font(SANS_BOLD, 12)
    item_font = font(SANS_PLAIN, 14)
    for col in range(3):
        cx = EDGE + col * (col_w + 16)
        y = first_row
        for region, headline in WIRE_ITEMS[col * per_column:
                                           (col + 1) * per_column]:
            draw.text((cx, y), region, font=tag_font,
                      fill=PALETTE[REGION_COLOUR[region]])
            y += 14
            y = put_text(draw, cx, y, headline, item_font, PALETTE["ink"],
                         col_w, gap=18)
            y += 3
            draw.line([cx, y, cx + col_w, y], fill=PALETTE["pale"], width=1)
            y += 6

    # Footer.
    foot_font = font(SANS_PLAIN, 13)
    note = ("Sources: Reuters, BBC, CNN, Associated Press, USA Today, "
            "Wall Street Journal. Headlines checked live on 28 Nov 2026.")
    fw = draw.textlength(note, font=foot_font)
    draw.text(((WIDTH - fw) / 2, HEIGHT - 24), note, font=foot_font,
              fill=PALETTE["grey"])
    return page


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    target = os.path.join(here, "entry.png")
    render_page().save(target, "PNG", optimize=True)
    print("wrote", target, os.path.getsize(target), "bytes")


if __name__ == "__main__":
    main()
