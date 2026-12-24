"""Device drawings (48px grid). The url(#g) gradient is the folder one."""

DARK, MID, SOFT, LIGHT, WHITE = "#3B4252", "#4C566A", "#7B88A1", "#D8DEE9", "#ECEFF4"
MUTED, RED, GREEN, YELLOW, ORANGE, FROST = "#AEB7C8", "#BF616A", "#A3BE8C", "#EBCB8B", "#D08770", "#88C0D0"


def r(x, y, w, h, fill, rx=2, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'


def c(x, y, rad, fill, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{fill}" {extra}/>'


def p(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def s(d, color, width=3):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            'stroke-linecap="round" stroke-linejoin="round"/>')


def box(x, y, w, h, fill, rx=4):
    """main rectangle with the theme's 1px shadow"""
    return r(x, y + 1, w, h, "#2E3440", rx, 'opacity=".25"') + r(x, y, w, h, fill, rx)


def disc(fill, rad=20):
    return c(24, 25, rad, "#2E3440", 'opacity=".25"') + c(24, 24, rad, fill)


def screen(x, y, w, h):
    return r(x, y, w, h, DARK) + p(
        f"M{x} {y + h - 6}l{w * .28:g} -{h * .35:g} {w * .24:g} {h * .3:g} {w * .18:g} -{h * .2:g} "
        f"{w * .3:g} {h * .3:g}v{6 - h * .05:g}h-{w}z", "url(#g)")


# ------------------------------------------------------------------ computers
computer = (box(4, 7, 40, 29, LIGHT) + p("M19 36h10l2 7H17z", SOFT) + r(14, 41, 20, 3, MUTED, 1.5)
            + screen(7, 10, 34, 22))
laptop = (box(8, 9, 32, 26, LIGHT) + screen(11, 12, 26, 19)
          + box(3, 35, 42, 5, MUTED, 2.5) + r(19, 35, 10, 2, SOFT, 1))
television = (s("M17 5l7 7 7-7", SOFT) + box(4, 11, 40, 29, MID) + screen(7, 14, 27, 23)
              + c(39, 18, 2, LIGHT) + c(39, 25, 2, LIGHT) + r(10, 41, 5, 3, SOFT, 1) + r(33, 41, 5, 3, SOFT, 1))


# ------------------------------------------------------------------------ drives
def hdd(badge=""):
    return (box(9, 4, 30, 40, LIGHT, 5) + c(24, 19, 11, MID) + c(24, 19, 8, "url(#g)") + c(24, 19, 2.5, WHITE)
            + r(14, 35, 13, 3, MUTED, 1.5) + c(33, 36.5, 2, GREEN) + badge)


removable = (box(9, 4, 30, 40, MID, 5) + p("M18 20l6-9 6 9h-4v9h-4v-9z", "url(#g)")
             + r(14, 35, 13, 3, SOFT, 1.5) + c(33, 36.5, 2, GREEN))
optical_drive = (box(5, 14, 38, 22, LIGHT) + r(10, 21, 28, 3, DARK, 1.5) + c(36, 30, 2, GREEN)
                 + r(10, 29, 12, 2, MUTED, 1))
multidisk = box(13, 4, 28, 34, SOFT, 5) + box(7, 10, 28, 34, LIGHT, 5) + c(21, 23, 9, MID) + c(21, 23, 6, "url(#g)") + c(
    21, 23, 2, WHITE) + r(12, 36, 11, 3, MUTED, 1.5) + c(29, 37.5, 2, GREEN)
cd = disc(LIGHT) + c(24, 24, 15, "url(#g)") + p("M24 9a15 15 0 0 1 15 15h-9a6 6 0 0 0-6-6z", WHITE,
                                              'opacity=".35"') + c(24, 24, 6, LIGHT) + c(24, 24, 2.5, DARK)
floppy = (box(7, 6, 34, 36, MID) + r(14, 6, 20, 13, LIGHT, 1) + r(26, 8, 5, 9, MID, 1)
          + r(12, 25, 24, 17, WHITE, 1) + r(15, 29, 18, 2, "url(#g)", 1) + r(15, 34, 14, 2, MUTED, 1))
sdcard = (p("M11 12l9-8h14a3 3 0 0 1 3 3v35a3 3 0 0 1-3 3H14a3 3 0 0 1-3-3z", MID)
          + "".join(r(x, 8, 3, 8, YELLOW, 1) for x in (20, 25, 30)) + r(15, 22, 18, 17, "url(#g)"))
usbstick = (box(17, 4, 14, 13, LIGHT, 1) + r(20, 8, 3, 3, MID, 0) + r(25, 8, 3, 3, MID, 0)
            + box(13, 16, 22, 29, "url(#g)", 5) + r(20, 36, 8, 3, WHITE, 1.5))
ram = (box(3, 14, 42, 18, "#5E81AC", 2) + "".join(r(x, 18, 7, 9, DARK, 1) for x in (7, 17, 27, 37 - 2))
       + "".join(r(x, 32, 2, 5, YELLOW, 0) for x in range(6, 42, 4)))
tape = box(4, 10, 40, 29, MID) + r(9, 15, 30, 15, LIGHT) + c(16, 22.5, 4.5, DARK) + c(32, 22.5, 4.5, DARK) + r(
    16, 21, 16, 3, DARK, 0) + p("M13 39l3-6h16l3 6z", DARK)
cpu = ("".join(r(x, 3, 3, 42, MUTED, 1) + r(3, x, 42, 3, MUTED, 1) for x in (14, 22.5, 31))
       + box(8, 8, 32, 32, MID) + r(15, 15, 18, 18, "url(#g)"))
usb = disc(MID) + s("M24 36V12M24 30l-8-6v-5M24 26l8-5v-3", WHITE) + p("M24 7l-4 7h8z", WHITE) + c(24, 36, 3.5, WHITE) + c(
    16, 18, 2.8, FROST) + r(29.500, 14, 5, 5, FROST, 1)


# ------------------------------------------------------------------------- audio
def speaker_body(x=12, w=24):
    mid = x + w / 2
    return (box(x, 4, w, 40, MID, 5) + c(mid, 14, 4, LIGHT) + c(mid, 14, 2, DARK)
            + c(mid, 30, w * .34, LIGHT) + c(mid, 30, w * .26, DARK) + c(mid, 30, w * .12, "url(#g)"))


def speaker(position=None, testing=False):
    """position: (column 0-2, row 0-2) of the speaker in the room"""
    body = speaker_body(8, 22) if (position or testing) else speaker_body()
    if testing:
        body += s("M34 10q5 6 0 12", FROST) + s("M39 6q9 10 0 20", FROST)
    if position:
        body += r(29, 29, 18, 16, WHITE, 4) + r(30, 30, 16, 14, DARK, 3)
        for row in range(3):
            for col in range(3):
                on = (col, row) == position
                body += c(33.500 + col * 4.500, 33 + row * 4, 2.200 if on else 1.100, FROST if on else SOFT)
    return body


speakers = (box(4, 9, 17, 31, MID) + box(27, 9, 17, 31, MID)
            + "".join(c(x, 17, 3, LIGHT) + c(x, 29, 6, LIGHT) + c(x, 29, 4, DARK) + c(x, 29, 2, "url(#g)")
                      for x in (12.500, 35.500)))
subwoofer = (box(6, 6, 36, 36, MID, 6) + c(24, 24, 14, LIGHT) + c(24, 24, 11, DARK) + c(24, 24, 5, "url(#g)"))
hifi = (box(4, 14, 40, 24, LIGHT) + r(8, 18, 20, 7, DARK) + r(10, 20.500, 10, 2, FROST, 1) + c(36, 22, 4.500, MID)
        + "".join(r(x, 30, 5, 3, SOFT, 1) for x in (8, 15, 22)) + c(36, 31, 2, GREEN))
headphones = (s("M10 32V23a14 14 0 0 1 28 0v9", MID, 4) + box(6, 27, 11, 16, "url(#g)", 5)
              + box(31, 27, 11, 16, "url(#g)", 5) + r(15, 29, 4, 12, DARK) + r(29, 29, 4, 12, DARK))
soundcard = (box(8, 12, 36, 22, "#5E81AC", 2) + r(4, 7, 4, 34, MUTED, 1) + r(14, 17, 10, 10, DARK, 1)
             + c(33, 19, 3, GREEN) + c(33, 28, 3, RED) + "".join(r(x, 34, 2, 5, YELLOW, 0) for x in range(16, 36, 4)))
microphone = (s("M13 21v3a11 11 0 0 0 22 0v-3M24 35v7M16 43h16", SOFT) + box(17, 4, 14, 26, LIGHT, 7)
              + "".join(r(20, y, 8, 2, MID, 1) for y in (10, 15, 20)))

# ---------------------------------------------------------------------- input
keyboard = (box(3, 12, 42, 24, LIGHT) + "".join(r(x, y, 4, 4, MID, 1) for y in (16, 22) for x in range(7, 40, 6))
            + r(13, 29, 22, 3.500, "url(#g)", 1))
mouse = box(13, 4, 22, 40, LIGHT, 11) + s("M24 5v15M14 20h20", MUTED, 2) + r(21.500, 9, 5, 9, "url(#g)", 2.500)
touchpad = box(6, 8, 36, 32, LIGHT) + r(9, 11, 30, 19, "url(#g)") + s("M24 32v7", MUTED, 2)
tablet_pen = (box(3, 10, 36, 29, MID) + r(8, 14, 26, 21, "url(#g)") + p("M41 8l5 3-13 25-4 3v-5z", LIGHT)
              + p("M29 39v-5l4 2z", DARK))
gamepad = (p("M14 13h20c7 0 11 12 11 20 0 8-7 7-12-1H15c-5 8-12 9-12 1 0-8 4-20 11-20z", MID)
           + s("M15 19v8M11 23h8", LIGHT) + c(34, 19, 2.200, GREEN) + c(38, 23, 2.200, RED)
           + c(30, 23, 2.200, FROST) + c(34, 27, 2.200, YELLOW))
dialpad = box(9, 4, 30, 40, MID) + "".join(c(x, y, 3, LIGHT) for x in (16, 24, 32) for y in (12, 20, 28)) + c(
    24, 37, 3, "url(#g)")
wiimote = (box(16, 3, 16, 42, LIGHT, 4) + s("M24 9v8M20 13h8", MID) + c(24, 23, 3, "url(#g)")
           + c(24, 31, 1.800, SOFT) + c(24, 36, 1.800, SOFT))

# ------------------------------------------------------------------------ mobile
phone = box(12, 3, 24, 42, MID, 5) + screen(15, 9, 18, 28) + r(20, 5.500, 8, 1.500, SOFT, .7) + c(24, 41, 2, SOFT)
tablet = box(8, 3, 32, 42, MID) + screen(11, 7, 26, 32) + c(24, 42, 1.700, SOFT)
pda = box(11, 3, 26, 42, LIGHT) + screen(15, 8, 18, 23) + c(24, 38, 4, MID) + c(17, 38, 2, SOFT) + c(31, 38, 2, SOFT)
player = box(12, 3, 24, 42, LIGHT, 5) + screen(15, 7, 18, 16) + c(24, 34, 8, MID) + c(24, 34, 3, LIGHT)


# ------------------------------------------------------------------- printing
def printer(badge=""):
    return (box(12, 4, 24, 16, WHITE, 2) + box(4, 16, 40, 21, MID) + r(10, 29, 28, 4, DARK, 1)
            + box(12, 30, 24, 14, LIGHT, 2) + r(16, 34, 16, 2, MUTED, 1) + r(16, 38, 11, 2, MUTED, 1)
            + c(37, 22, 2, GREEN) + badge)


scanner = (p("M6 17l5-11h26l5 11z", MID) + p("M11 15l3-7h20l3 7z", "url(#g)") + box(4, 19, 40, 19, LIGHT)
           + r(9, 25, 30, 3, DARK, 1.500) + c(36, 33, 2, GREEN))

# --------------------------------------------------------------------- cameras
camera_photo = (r(10, 6, 12, 8, SOFT) + box(4, 10, 40, 31, MID, 5) + c(24, 26, 11, LIGHT) + c(24, 26, 8.500, "#2E3440")
                + c(24, 26, 6, "url(#g)") + c(22, 24, 1.800, WHITE, 'opacity=".7"') + c(38, 15.500, 2, RED))
camera_video = (box(4, 13, 29, 24, MID) + p("M33 21l11-7v22l-11-7z", SOFT) + c(14, 25, 6, "url(#g)")
                + c(27, 19, 2.200, RED))
webcam = (p("M15 44l4-9h10l4 9z", SOFT) + disc(LIGHT, 0) + c(24, 21, 17, LIGHT) + c(24, 21, 11, DARK)
          + c(24, 21, 7, "url(#g)") + c(21.500, 18.500, 2, WHITE, 'opacity=".7"') + c(24, 6.500, 1.500, GREEN))


# -------------------------------------------------------------------------- network
def network(badge):
    return disc("url(#g)") + badge


nic = (box(9, 11, 36, 24, GREEN, 2) + r(4, 6, 5, 36, MUTED, 1) + box(14, 16, 14, 13, DARK, 2) + r(32, 18, 8, 9, MID, 1)
       + "".join(r(x, 35, 2, 5, YELLOW, 0) for x in range(17, 38, 4)))
server = "".join(box(7, y, 34, 11, LIGHT, 3) + c(14, y + 5.500, 2, GREEN) + r(23, y + 4, 13, 3, MID, 1.500)
                 for y in (5, 18.500, 32))
modem = (s("M13 24L9 7M35 24l4-17", SOFT) + box(4, 24, 40, 16, MID)
         + "".join(c(x, 32, 2, col) for x, col in ((12, GREEN), (20, GREEN), (28, YELLOW), (36, SOFT))))
vpn = network(s("M17 23v-5a7 7 0 0 1 14 0v5", WHITE, 3.500) + r(13, 22, 22, 16, WHITE, 3) + c(24, 29, 3, MID)
              + r(22.500, 30, 3, 5, MID, 1))
wired = network(r(19, 9, 10, 9, WHITE) + r(8, 30, 10, 9, WHITE) + r(30, 30, 10, 9, WHITE)
                + s("M24 18v7M13 30v-5h22v5", WHITE))
wireless = network(s("M10 19q14-12 28 0M15 26q9-8 18 0", WHITE, 3.500) + c(24, 34, 4, WHITE))
bluetooth = network(s("M16 17l16 14-8 7V10l8 7-16 14", WHITE))

# ------------------------------------------------------------------------ other
serial = (p("M4 15h40l-5 17a4 4 0 0 1-4 3H13a4 4 0 0 1-4-3z", LIGHT)
          + "".join(c(x, 22, 2.200, DARK) for x in (13, 18.500, 24, 29.500, 35))
          + "".join(c(x, 29, 2.200, DARK) for x in (16, 21.500, 27, 32.500)))
ups = (box(10, 4, 28, 40, MID) + r(15, 9, 18, 9, DARK) + r(18, 12.500, 9, 2, GREEN, 1)
       + p("M27 22l-9 12h6l-3 9 9-13h-6z", YELLOW))
battery = (r(18, 3, 12, 6, SOFT) + box(12, 7, 24, 37, LIGHT) + r(16, 20, 16, 20, GREEN)
           + p("M26 12l-8 14h6l-2 12 9-15h-6z", WHITE))

_printer_net = c(38, 38, 8, "url(#g)") + s("M33.500 36q4.500-4 9 0", WHITE, 2) + c(38, 41, 1.500, WHITE)
_fw = (r(30, 3, 15, 10, ORANGE, 3) + s("M34 8h7", WHITE, 2))

DEVICES = {
    "computer": computer, "computer-laptop": laptop, "video-television": television,
    "drive-harddisk": hdd(), "drive-harddisk-ieee1394": hdd(_fw), "drive-multidisk": multidisk,
    "drive-removable-media": removable, "drive-optical": optical_drive, "media-optical": cd,
    "media-floppy": floppy, "media-flash": sdcard, "media-flash-memory-stick": usbstick,
    "media-memory": ram, "gnome-dev-memory": ram, "media-tape": tape, "cpu": cpu, "bus-usb": usb,
    "audio-speakers": speakers, "audio-subwoofer": subwoofer,
    "audio-subwoofer-testing": subwoofer + s("M40 8q5 4 4 11", FROST), "hifi": hifi,
    "audio-headphones": headphones, "audio-card": soundcard, "audio-input-microphone": microphone,
    "input-keyboard": keyboard, "input-mouse": mouse, "input-touchpad": touchpad,
    "input-tablet": tablet_pen, "input-gaming": gamepad, "input-dialpad": dialpad, "wiimotedev": wiimote,
    "phone": phone, "blueman-smart-phone": phone, "tablet": tablet, "pda": pda, "multimedia-player": player,
    "printer": printer(), "gnome-dev-printer-new": printer(c(10, 10, 8, GREEN) + s("M10 6v8M6 10h8", WHITE, 2.500)),
    "printer-network": printer(_printer_net), "scanner": scanner,
    "camera-photo": camera_photo, "camera-video": camera_video, "camera-web": webcam,
    "network-card": nic, "network-server": server, "network-modem": modem, "network-vpn": vpn,
    "network-wired": wired, "network-wireless": wireless, "bluetooth": bluetooth,
    "serial-port": serial, "uninterruptible-power-supply": ups, "battery": battery,
}

_POSITIONS = {"left": (0, 0), "center": (1, 0), "right": (2, 0), "left-side": (0, 1), "right-side": (2, 1),
              "left-back": (0, 2), "center-back": (1, 2), "right-back": (2, 2), "mono": (1, 1)}
for _name, _pos in _POSITIONS.items():
    DEVICES[f"audio-speaker-{_name}"] = speaker(_pos)
    DEVICES[f"audio-speaker-{_name}-testing"] = speaker(_pos, True)
