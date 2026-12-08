"""The downloadable ticket: a PNG with the participant's details and a QR code."""

import io

import segno
from django.conf import settings
from PIL import Image, ImageDraw, ImageFont

from .models import Registration

WIDTH, HEIGHT = 1200, 520
INK = "#12072B"
LIME = "#D4FF3F"
STUB = 400  # Width of the right-hand part that holds the QR code.


def ticket_url(registration: Registration) -> str:
    """What the QR code contains: the confirmation page of this registration."""
    if not isinstance(registration, Registration):
        raise TypeError("registration must be a Registration")

    return f"{settings.FRONTEND_URL}/registration/{registration.code}"


def _qr_image(data: str, size: int) -> Image.Image:
    if not isinstance(data, str):
        raise TypeError("data must be a string")
    if not isinstance(size, int) or isinstance(size, bool):
        raise TypeError("size must be an integer")

    buffer = io.BytesIO()
    # Border of 4 modules is the quiet zone scanners need.
    segno.make(data, error="m").save(buffer, kind="png", scale=10, border=4, dark=INK)
    buffer.seek(0)
    return Image.open(buffer).convert("RGB").resize((size, size), Image.Resampling.NEAREST)


def _write(
    draw: ImageDraw.ImageDraw, position: tuple[int, int], text: str, size: int, max_width: int
) -> None:
    """Draw one line, shortened with "..." if it does not fit."""
    if not isinstance(draw, ImageDraw.ImageDraw):
        raise TypeError("draw must be an ImageDraw")
    if not isinstance(position, tuple):
        raise TypeError("position must be a tuple")
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    for name, value in (("size", size), ("max_width", max_width)):
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError(f"{name} must be an integer")

    font = ImageFont.load_default(size=size)
    if draw.textlength(text, font=font) > max_width:
        while text and draw.textlength(f"{text}...", font=font) > max_width:
            text = text[:-1]
        text = f"{text}..."
    draw.text(position, text, font=font, fill=INK)


def render_ticket(registration: Registration) -> bytes:
    if not isinstance(registration, Registration):
        raise TypeError("registration must be a Registration")

    event = registration.event
    where = "Online" if event.mode == event.Mode.ONLINE else event.venue
    image = Image.new("RGB", (WIDTH, HEIGHT), LIME)
    draw = ImageDraw.Draw(image)
    left, room = 56, WIDTH - STUB - 96

    _write(draw, (left, 44), settings.SITE_NAME, 28, room)
    _write(draw, (left, 96), event.name, 62, room)
    _write(draw, (left, 190), f"{event.date:%d %B %Y}, {event.start_time:%H:%M}", 30, room)
    _write(draw, (left, 232), where, 30, room)
    _write(draw, (left, 318), "NAME", 20, room)
    _write(draw, (left, 346), registration.full_name, 38, room)
    _write(draw, (left, 416), "TICKET", 20, room)
    _write(draw, (left, 444), registration.ticket_category.name, 34, room)

    # Tear line between the ticket and its stub.
    for y in range(24, HEIGHT - 24, 28):
        draw.line([(WIDTH - STUB, y), (WIDTH - STUB, y + 14)], fill=INK, width=4)
    qr_left = WIDTH - STUB + 40
    image.paste(_qr_image(ticket_url(registration), 320), (qr_left, 70))
    _write(draw, (qr_left, 414), registration.code, 32, 320)

    output = io.BytesIO()
    image.save(output, format="PNG", optimize=True)
    return output.getvalue()
