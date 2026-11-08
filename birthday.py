"""Celebrate with colorful birthday greetings in 25 languages."""

import shutil
import sys
import time
import unicodedata


GREETINGS = [
    ("English", "Happy Birthday!"),
    ("Spanish", "¡Feliz cumpleaños!"),
    ("French", "Joyeux anniversaire !"),
    ("German", "Alles Gute zum Geburtstag!"),
    ("Italian", "Buon compleanno!"),
    ("Portuguese", "Feliz aniversário!"),
    ("Dutch", "Gefeliciteerd met je verjaardag!"),
    ("Swedish", "Grattis på födelsedagen!"),
    ("Norwegian", "Gratulerer med dagen!"),
    ("Danish", "Tillykke med fødselsdagen!"),
    ("Finnish", "Hyvää syntymäpäivää!"),
    ("Polish", "Wszystkiego najlepszego z okazji urodzin!"),
    ("Czech", "Všechno nejlepší k narozeninám!"),
    ("Greek", "Χρόνια πολλά!"),
    ("Russian", "С днём рождения!"),
    ("Ukrainian", "З днем народження!"),
    ("Arabic", "عيد ميلاد سعيد!"),
    ("Hindi", "जन्मदिन मुबारक हो!"),
    ("Bengali", "শুভ জন্মদিন!"),
    ("Chinese", "生日快乐！"),
    ("Japanese", "お誕生日おめでとう！"),
    ("Korean", "생일 축하합니다!"),
    ("Vietnamese", "Chúc mừng sinh nhật!"),
    ("Thai", "สุขสันต์วันเกิด!"),
    ("Indonesian", "Selamat ulang tahun!"),
]

BACKGROUND = "\033[48;2;13;17;34m"
CLEAR_SCREEN = "\033[2J\033[H"
PALETTE = [
    (255, 105, 180),  # pink
    (255, 210, 80),   # gold
    (90, 220, 255),   # sky blue
    (150, 255, 160),  # mint
    (195, 145, 255),  # lavender
    (255, 140, 90),   # orange
]

# A compact block font keeps the heading large while fitting most terminals.
FONT = {
    "A": (" ### ", "#   #", "#####", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#### ", "#   #", "#### "),
    "D": ("#### ", "#   #", "#   #", "#   #", "#### "),
    "H": ("#   #", "#   #", "#####", "#   #", "#   #"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "#####"),
    "P": ("#### ", "#   #", "#### ", "#    ", "#    "),
    "R": ("#### ", "#   #", "#### ", "#  # ", "#   #"),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  "),
    "Y": ("#   #", " # # ", "  #  ", "  #  ", "  #  "),
    "!": ("  #  ", "  #  ", "  #  ", "     ", "  #  "),
}


def display_width(text):
    """Return a practical terminal width for the greeting text."""
    width = 0
    for character in text:
        width += character_width(character)
    return width


def character_width(character):
    """Return the number of terminal columns used by one character."""
    if unicodedata.category(character).startswith("M") or character == "\u200d":
        return 0
    return 2 if unicodedata.east_asian_width(character) in ("W", "F") else 1


def wrap_text(text, max_width):
    """Wrap a greeting so long translations stay inside the terminal."""
    lines = []
    current = ""
    for word in text.split():
        candidate = word if not current else current + " " + word
        if current and display_width(candidate) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
        while display_width(current) > max_width:
            piece = ""
            remainder = ""
            for character in current:
                if not piece or display_width(piece + character) <= max_width:
                    piece += character
                else:
                    remainder += character
            lines.append(piece)
            current = remainder
    if current:
        lines.append(current)
    return lines or [""]


def heading_rows():
    """Create the five-row block-letter heading."""
    words = ("HAPPY", "BIRTHDAY!")
    rows = []
    for word in words:
        for row_number in range(5):
            rows.append("  ".join(FONT[letter][row_number] for letter in word))
    return rows


def build_screen(index, frame, width, height):
    """Build a centered screen of colored characters for one animation frame."""
    canvas = [[" " for _ in range(width)] for _ in range(height)]
    colors = [[None for _ in range(width)] for _ in range(height)]

    def put(x, y, text, color):
        if y < 0 or y >= height:
            return
        cursor = x
        for character in text:
            char_width = character_width(character)
            if char_width == 0:
                if 0 <= cursor - 1 < width and 0 <= y < height:
                    canvas[y][cursor - 1] += character
                continue
            if 0 <= cursor < width:
                canvas[y][cursor] = character
                colors[y][cursor] = color
            if char_width == 2 and 0 <= cursor + 1 < width:
                canvas[y][cursor + 1] = " "
                colors[y][cursor + 1] = color
            cursor += char_width

    # Falling confetti moves independently from the greeting timer.
    symbols = ("*", "+", ".", "x", "o")
    for particle in range(32):
        x = (particle * 37 + particle * particle * 11) % max(width, 1)
        y = (frame * (1 + particle % 3) // 2 + particle * 7) % max(height, 1)
        if (x + y + frame // 3) % 4:
            put(x, y, symbols[(particle + frame // 2) % len(symbols)],
                PALETTE[(particle + frame // 3) % len(PALETTE)])

    # Twinkling stars stay in the background, behind the centered text.
    for star in range(12):
        x = (star * 23 + 5) % max(width, 1)
        y = (star * 11 + 2) % max(height, 1)
        if (frame + star) % 4 != 0:
            put(x, y, "*", PALETTE[(star + frame // 4) % len(PALETTE)])

    language, greeting = GREETINGS[index]
    greeting_lines = wrap_text(greeting, max(1, width - 8))
    content = []
    if width >= 61:
        title = heading_rows()
        content.extend((line, PALETTE[0]) for line in title[:5])
        content.extend((line, PALETTE[1]) for line in title[5:])
    else:
        content.append(("HAPPY BIRTHDAY!", PALETTE[0]))
    content.append(("-" * min(25, max(3, width - 4)), PALETTE[2]))
    content.append((f"{language}  |  {index + 1} of {len(GREETINGS)}", PALETTE[1]))
    content.extend((line, PALETTE[2]) for line in greeting_lines)
    content.append(("  *  +  *  +  *  +  *  ", PALETTE[4]))
    content.append(("A new greeting every 2 seconds", PALETTE[3]))
    content.append(("Press Ctrl+C to exit", PALETTE[4]))

    start_y = max(0, (height - len(content)) // 2)
    for offset, (text, color) in enumerate(content):
        text_width = display_width(text)
        x = max(0, (width - text_width) // 2)
        put(x, start_y + offset, text, color)

    output = [BACKGROUND + CLEAR_SCREEN]
    for row_number, (row, row_colors) in enumerate(zip(canvas, colors)):
        active_color = None
        for character, color in zip(row, row_colors):
            if color != active_color:
                if color is None:
                    output.append(BACKGROUND)
                else:
                    red, green, blue = color
                    output.append(f"\033[38;2;{red};{green};{blue}m")
                active_color = color
            output.append(character)
        output.append(BACKGROUND)
        if row_number < height - 1:
            output.append("\r\n")
    return "".join(output)


def main():
    """Animate confetti continuously and change greetings every two seconds."""
    frame_duration = 0.12
    started = time.monotonic()
    frame = 0
    try:
        # The alternate screen keeps the user's terminal contents untouched.
        sys.stdout.write("\033[?1049h\033[?25l" + BACKGROUND)
        sys.stdout.flush()
        while True:
            width, height = shutil.get_terminal_size((80, 24))
            elapsed = time.monotonic() - started
            greeting_index = int(elapsed // 2) % len(GREETINGS)
            sys.stdout.write(build_screen(greeting_index, frame, width, height))
            sys.stdout.flush()
            frame += 1
            time.sleep(frame_duration)
    except KeyboardInterrupt:
        pass
    finally:
        # Restore the cursor and return to the original terminal screen.
        sys.stdout.write("\033[?25h\033[0m\033[?1049l\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
