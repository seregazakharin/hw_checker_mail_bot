import collections
import enum
import json
import random


class Level(enum.IntEnum):
    NONE = 0
    LOW = 1
    HIGH = 2


_LOW_THRESHOLD = 0.4
_HIGH_THRESHOLD = 0.85


class Report:
    def __init__(self, obj):
        self.from_binary = obj.get("from_binary", False)
        self.my = obj["my"]
        self.left = File(obj["left_file"])
        self.right = File(obj["right_file"])
        self.tiles = list(map(Tile, obj["tiles"]))
        self.total_len = None

    def percent(self):
        if not self.total_len:
            self.total_len = sum(map(lambda tile: tile.length, self.tiles))
        return 2 * self.total_len / (self.left.length + self.right.length)

    def level(self):
        if self.percent() < _LOW_THRESHOLD:
            return Level.NONE
        elif self.percent() < _HIGH_THRESHOLD:
            return Level.LOW
        else:
            return Level.HIGH

    def header(self):
        percent = 100.0 * self.percent()
        from_binary = "ДА" if self.from_binary else "НЕТ"
        html = (
            f"<h2>Сходство: {percent:.2f}\u00A0%<a href='#top'>↑</a></h2>"
            f"<h3>Из\u00A0двоичного: {from_binary}"
        )
        plain = f"Mean percent: {percent:.2f} %, {self.from_binary=}\n"
        return html, plain


class File:
    def __init__(self, obj):
        self.name = obj["filename"]
        self.length = obj["length"]

    def timestamp_from_filename(self):
        parts = self.name.split("/")[-1].split("-")

        if len(parts) < 6:
            return None

        try:
            return tuple(map(int, parts[:6]))
        except ValueError:
            return None


class Tile:
    def __init__(self, obj):
        self.length = obj["length"]
        self.left = Fragment.decode(obj["left"])
        self.right = Fragment.decode(obj["right"])
        self.color = None

    def get_left(self):
        return self.left

    def get_right(self):
        return self.right

    def __str__(self):
        return f"{self.length}, {self.left}, {self.right}, {self.color}"


class Fragment(collections.namedtuple("Fragment", "starting following")):
    @staticmethod
    def decode(obj):
        return Fragment(
            Coord.decode(obj["starting"]), Coord.decode(obj["following"])
        )


class Coord(collections.namedtuple("Coord", "line col")):
    @staticmethod
    def decode(obj):
        return Coord(obj["line"], obj["col"])


class Color(collections.namedtuple("Color", "r g b")):
    @staticmethod
    def random():
        rand = lambda: random.randint(100, 200)
        r = rand()
        g = rand()
        b = rand()
        return Color(r, g, b)

    def __str__(self):
        return "#{:02x}{:02x}{:02x}".format(*self)

    def dist(self, other):
        return sum(map(lambda x: x * x, map(lambda x, y: x - y, self, other)))

    @staticmethod
    def random_contrast(known, hoops=20):
        color, max_dist = None, -1
        for _ in range(hoops):
            new = Color.random()
            dist = sum(map(new.dist, known))
            if dist > max_dist:
                color = new
                max_dist = dist
        return color


def format_report(report_file, subm_ts=None):
    with open(report_file) as r:
        return format_report_content(json.loads(r.read()), subm_ts)


def format_report_content(content, subm_ts=None):
    report = list(map(Report, content))
    report = [item for item in report if item.level() != Level.NONE]
    report = [item for item in report if younger(item, subm_ts)]

    report_steal = filter(lambda item: not item.my, report)
    report_my = filter(lambda item: item.my, report)

    level_steal, html_steal, plain_steal, n_steal = format_report_part(
        report_steal
    )
    level_my, html_my, plain_my, n_my = format_report_part(report_my)

    html = f"""
    <p>
        <a href="#steal" accesskey="ч">[<b>Ч</b>ужие ({n_steal})]</a>
        <a href="#my" accesskey="м">[<b>М</b>ои ({n_my})]</a>
        (промотка ввер<u>х</u>&nbsp;&mdash; буква <u>х</u>)
    </p>
    <h1>
        <a name='steal'>Чужие ({n_steal})</a>
        <a href='#top' accesskey="х">↑</a>
    </h1>
    {html_steal}
    <h1><a name='my'>Мои ({n_my})</a> <a href='#top'>↑</a></h1>
    {html_my}
    """
    # В accesskey буква «х» — кириллическая
    lined = lambda text: text + "\n" + "=" * len(text)
    stealed_hdr = lined("Чужие")
    my_hdr = lined("Мои")
    plain = f"{stealed_hdr}\n{plain_steal}\n\n{my_hdr}\n{plain_my}"
    return level_steal, max(level_steal, level_my), html, plain


def younger(item, subm_ts):
    left_ts = item.left.timestamp_from_filename()
    right_ts = item.right.timestamp_from_filename()
    subm_ts = subm_ts and subm_ts.timetuple()[:6]
    right_ts = right_ts or subm_ts

    if left_ts is None or right_ts is None:
        return True
    else:
        return left_ts < right_ts


def format_report_part(report):
    report = sorted(report, key=Report.percent, reverse=True)
    level = max(map(Report.level, report), default=Level.NONE)

    formatted = list(map(format_report_item, report))
    fst = lambda t: t[0]
    snd = lambda t: t[1]
    return (
        level,
        "".join(map(fst, formatted)),
        "\n".join(map(snd, formatted)),
        len(formatted),
    )


WHITE = Color(255, 255, 255)
BLACK = Color(0, 0, 0)


def format_report_item(report):
    known_colors = []
    for tile in report.tiles:
        color = Color.random_contrast(known_colors)
        tile.color = color
        known_colors.append(color)

    header, plain_header = report.header()
    left = format_file(report.left, Tile.get_left, report.tiles)
    right = format_file(report.right, Tile.get_right, report.tiles)
    tbody = "".join(map((lambda l, r: f"<tr>{l}{r}</tr>"), left[0], right[0]))
    plain = plain_header + left[1] + right[1]
    return f"{header}<table valign=top>{tbody}</table>", plain


FormatSeqItem = collections.namedtuple("FormatSeqItem", "coord color")


def format_file(file, selector, tiles):
    format_seq = []
    for t in sorted(tiles, key=selector):
        format_seq.append(FormatSeqItem(selector(t).starting, t.color))
        format_seq.append(FormatSeqItem(selector(t).following, None))

    for i in range(len(format_seq) - 1):
        assert format_seq[i].coord <= format_seq[i + 1].coord

    total_len = sum(map(lambda tile: tile.length, tiles))
    percent = total_len / file.length * 100.0

    head = (
        f"<td align=center><h3>{file.name}<br>"
        + f"({percent:.2f} %, {total_len}, {file.length})</h3></td>"
    )

    plain = f"{file.name}: {percent:.2f} %, {total_len}, {file.length}\n"

    def file_chars():
        try:
            with open(file.name, errors="replace") as f:
                for line_no, line in enumerate(f):
                    for col, char in enumerate(line):
                        yield Coord(line_no + 1, col + 1), char
        except FileNotFoundError:
            pass

    res = ""
    spec = {"<": "&lt;", ">": "&gt;", "&": "&amp;"}
    for coord, char in file_chars():
        while format_seq and coord >= format_seq[0].coord:
            color = format_seq[0].color
            if color:
                res += '<span style="background-color: {}">'.format(color)
            else:
                res += "</span>"
            format_seq = format_seq[1:]
        res += spec.get(char, char)

    body = f"<td><pre>{res}</pre></td>"

    return (head, body), plain
