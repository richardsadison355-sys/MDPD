"""Use the same real logo asset already selected by the MDPD portal."""
from pathlib import Path
from reportlab.lib.utils import ImageReader
from functools import lru_cache
@lru_cache(maxsize=1)
def logo():
    return ImageReader(str(Path(__file__).resolve().parent/'static'/'mdpd-official-logo.png'))
def draw_logo(c,x,y,size):
    c.drawImage(logo(),x,y,width=size,height=size,preserveAspectRatio=True,anchor='c',mask='auto')
