"""Classroom Tech branding shared by the dashboard and the PDF guide."""

import base64
import os

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

BRAND = {
    "org": "Classroom Tech",
    "author": "Satyaki Das",
    "role": "Founder, Classroom Tech",
    "phone": "+91 89818 38547",
    "whatsapp": "https://wa.me/918981838547",
    "tel": "tel:+918981838547",
    "site": "classroomtech.in",
    "site_url": "https://classroomtech.in",
    "instagram": "@classroom.2015",
    "instagram_url": "https://instagram.com/classroom.2015",
}

# Newton-style theme used across Classroom Tech material
DARK = "#16191D"
DARKER = "#0B0C0E"
BLUE = "#0673F9"
ORANGE = "#D17300"
CARD = "#F6F7F9"

LOGO_LIGHT = os.path.join(ASSETS, "logo_light.png")  # for dark backgrounds
LOGO_DARK = os.path.join(ASSETS, "logo_dark.png")    # for white backgrounds


def logo_b64(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()
