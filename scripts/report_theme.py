"""Apply the reader's monochrome/blue palette to web SVGs without altering geometry."""
import re

PALETTE = {
    '#172b3a': '#171717', '#192f3e': '#171717',
    '#536b7b': '#525252', '#536875': '#525252', '#546777': '#525252',
    '#245bc6': '#1763b2', '#245b86': '#1763b2', '#8050a5': '#1763b2',
    '#087f83': '#737373', '#287c45': '#404040',
    '#cbd7df': '#dedede', '#cad4dc': '#dedede', '#d0dbe3': '#dedede',
    '#f1f5f8': '#f7f7f7', '#f3f7fa': '#f7f7f7', '#f3f6f9': '#f7f7f7',
}


def monochrome_svg(svg):
    return re.sub(r'#[0-9a-fA-F]{6}\b', lambda match: PALETTE.get(match[0].lower(), match[0]), svg)
