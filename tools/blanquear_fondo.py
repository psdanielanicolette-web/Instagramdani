#!/usr/bin/env python3
"""Lleva a blanco puro (#FFFEFE) el fondo grisáceo/viñeta de las ilustraciones de Nano Banana,
sin tocar las líneas ni los elementos pintados. Uso: python3 tools/blanquear_fondo.py assets/feed/fotos/*.png"""
import sys
import numpy as np
from PIL import Image

for f in sys.argv[1:]:
    a = np.asarray(Image.open(f).convert("RGB")).astype(np.float32)
    mx, mn = a.max(2), a.min(2)
    neutro = (mx - mn) < 14                      # grises (sin color de la paleta)
    t = np.clip((mn - 200) / 35, 0, 1) * neutro  # 200→235: se funde hacia blanco
    blanco = np.array([255, 254, 254], np.float32)
    a = a * (1 - t[..., None]) + blanco * t[..., None]
    Image.fromarray(a.round().astype(np.uint8)).save(f)
    print(f)
