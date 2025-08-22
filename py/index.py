
"""
Bunga Soswet Animation (Tkinter)
--------------------------------
Animasi bunga berkelopak banyak yang berputar & berdenyut.
Tidak butuh library eksternal (hanya Tkinter bawaan Python).

Author: (isi namamu)
"""

import math
import tkinter as tk
from typing import List, Tuple

# =========================
# Konfigurasi Utama
# =========================
WIDTH, HEIGHT = 800, 800          # Ukuran kanvas
FPS = 60                          # Frame per second (target)
PETAL_COUNT = 12                  # Jumlah kelopak
PETAL_LENGTH = 240                # Panjang dasar kelopak (px)
PETAL_WIDTH = 110                 # Lebar dasar kelopak (px)
OUTLINE_WIDTH = 1                 # Ketebalan garis tepi
BACKGROUND = "#0b0f1a"            # Warna latar
CENTER_RADIUS = 24                # Radius lingkaran tengah

# Dinamika animasi
ROTATION_SPEED = math.radians(20) / FPS   # rad/frame (putaran halus)
PULSE_SPEED = 2 * math.pi / (2.5 * FPS)   # siklus pulsing ~2.5 detik
COLOR_SHIFT_SPEED = 2 * math.pi / (8 * FPS)

# =========================
# Util Warna & Geometri
# =========================
def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))

def hsl_to_hex(h: float, s: float, l: float) -> str:
    """
    Konversi HSL [0..1] ke hex '#RRGGBB'.
    Implementasi ringan agar tidak pakai colorsys (lebih mudah dikontrol).
    """
    h = h % 1.0
    s = clamp01(s)
    l = clamp01(l)

    def hue_to_rgb(p, q, t):
        t = (t + 1.0) % 1.0
        if t < 1/6: return p + (q - p) * 6 * t
        if t < 1/2: return q
        if t < 2/3: return p + (q - p) * (2/3 - t) * 6
        return p

    if s == 0:
        r = g = b = l
    else:
        q = l + s - l * s if l < 0.5 else l + s - l * s
        p = 2 * l - q
        r = hue_to_rgb(p, q, h + 1/3)
        g = hue_to_rgb(p, q, h)
        b = hue_to_rgb(p, q, h - 1/3)

    return "#{:02x}{:02x}{:02x}".format(int(r * 255), int(g * 255), int(b * 255))

def rotate_point(x: float, y: float, angle: float) -> Tuple[float, float]:
    """Rotasi titik (x, y) terhadap (0, 0) sebesar 'angle' (radian)."""
    ca, sa = math.cos(angle), math.sin(angle)
    return (x * ca - y * sa, x * sa + y * ca)

def translate_point(x: float, y: float, dx: float, dy: float) -> Tuple[float, float]:
    return x + dx, y + dy

# =========================
# Pembuatan Bentuk Kelopak
# =========================
def make_petal_points(length: float, width: float, steps: int = 40) -> List[Tuple[float, float]]:
    """
    Bentuk kelopak simetris menyerupai 'ellipse tapered':
    - Sumbu X = panjang kelopak (arah ke depan)
    - Sumbu Y = lebar (melebar di tengah, mengecil di pangkal & ujung)
    Dibangun sebagai path tertutup (pergi di sisi atas, kembali di sisi bawah).
    """
    points_top = []
    points_bottom = []

    for i in range(steps + 1):
        t = i / steps  # 0..1 dari pangkal -> ujung
        x = t * length
        # Kurva profil lebar: mulus, maximum di t ~ 0.55
        envelope = math.sin(math.pi * t) ** 0.8
        y = (width / 2.0) * envelope

        points_top.append((x, -y))     # sisi atas (negatif Y ke atas kanvas)
        points_bottom.append((x, y))   # sisi bawah

    # Tutup path dengan kembali dari ujung ke pangkal via sisi bawah (dibalik)
    points = points_top + list(reversed(points_bottom))
    # Geser agar pangkal kelopak berada di (0,0) dan memanjang ke arah +X
    # (sudah sesuai)
    return points

def transform_points(points: List[Tuple[float, float]],
                     angle: float,
                     center: Tuple[float, float],
                     scale: float = 1.0) -> List[float]:
    """
    Rotasi, skala, lalu translasi semua titik; hasil dalam format flat list [x1,y1,x2,y2,...]
    untuk tk.Canvas.create_polygon.
    """
    cx, cy = center
    out: List[float] = []
    for (x, y) in points:
        x *= scale
        y *= scale
        xr, yr = rotate_point(x, y, angle)
        xt, yt = translate_point(xr, yr, cx, cy)
        out.extend([xt, yt])
    return out

# =========================
# Kelas Animasi
# =========================
class SoswetFlower:
    def __init__(self, canvas: tk.Canvas):
        self.canvas = canvas
        self.center = (WIDTH / 2, HEIGHT / 2)
        self.base_petal = make_petal_points(PETAL_LENGTH, PETAL_WIDTH, steps=44)

        self.angle = 0.0
        self.pulse_phase = 0.0
        self.color_phase = 0.0

        self.petals_ids: List[int] = []
        self.center_id: int = -1

        self._init_draw()

    def _init_draw(self) -> None:
        """Gambar awal (placeholder), objek akan di-update setiap frame."""
        for _ in range(PETAL_COUNT):
            pid = self.canvas.create_polygon(0, 0, 0, 0, fill="", outline="", width=OUTLINE_WIDTH, smooth=True)
            self.petals_ids.append(pid)
        self.center_id = self.canvas.create_oval(0, 0, 0, 0, fill="", outline="")

    def _compute_scale(self) -> float:
        """Hitung skala pulsing yang halus."""
        # Skala berdenyut antara ~0.92 dan ~1.08
        return 1.0 + 0.08 * math.sin(self.pulse_phase)

    def _petal_color(self, i: int) -> str:
        """Gradasi warna antar kelopak + pergeseran bertahap (animasi)."""
        hue = (self.color_phase + i / PETAL_COUNT) % 1.0
        sat = 0.65
        lum = 0.55
        return hsl_to_hex(hue, sat, lum)

    def _center_color(self) -> str:
        """Warna pusat bunga kontras lembut."""
        hue = (self.color_phase + 0.15) % 1.0
        return hsl_to_hex(hue, 0.7, 0.45)

    def update(self) -> None:
        """Render 1 frame animasi."""
        self.angle += ROTATION_SPEED
        self.pulse_phase += PULSE_SPEED
        self.color_phase = (self.color_phase + COLOR_SHIFT_SPEED / (2 * math.pi)) % 1.0

        scale = self._compute_scale()

        # Gambar kelopak
        for i, pid in enumerate(self.petals_ids):
            angle_i = self.angle + i * (2 * math.pi / PETAL_COUNT)
            coords = transform_points(self.base_petal, angle_i, self.center, scale=scale)
            self.canvas.coords(pid, *coords)
            self.canvas.itemconfig(pid, fill=self._petal_color(i), outline="#0a0a14")

        # Gambar pusat bunga
        cr = CENTER_RADIUS * (0.9 + 0.1 * math.sin(self.pulse_phase * 1.2))
        cx, cy = self.center
        self.canvas.coords(self.center_id, cx - cr, cy - cr, cx + cr, cy + cr)
        self.canvas.itemconfig(self.center_id, fill=self._center_color(), outline="")

# =========================
# Loop Aplikasi
# =========================
class App:
    def __init__(self, root: tk.Tk):
        root.title("Bunga Soswet — Python Tkinter")
        root.configure(bg=BACKGROUND)
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BACKGROUND, highlightthickness=0)
        self.canvas.pack()

        self.flower = SoswetFlower(self.canvas)
        self._run_animation()

    def _run_animation(self) -> None:
        """Scheduler sederhana berbasis after() untuk mencapai ~FPS."""
        self.flower.update()
        delay_ms = int(1000 / FPS)
        self.canvas.after(delay_ms, self._run_animation)

def main() -> None:
    root = tk.Tk()
    App(root)
    root.mainloop()

if __name__ == "__main__":
    main()

print("hendra")