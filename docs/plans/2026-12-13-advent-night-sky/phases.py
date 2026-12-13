"""Draw an illustrative, continuous-disc view of Moon Lantern's 32 phase samples."""
import math
from pathlib import Path

parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="440" viewBox="0 0 960 440">',
         '<rect width="960" height="440" rx="12" fill="#101b35"/>']
for i in range(32):
    cx, cy = 60 + i % 8 * 120, 54 + i // 8 * 106
    radius = 31
    p = i / 32
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="#303b52" stroke="#9aa8bb" stroke-width="1"/>')
    if i:
        left, right = [], []
        for j in range(65):
            y = -1 + 2 * j / 64
            limb = math.sqrt(max(0, 1 - y * y))
            edge = limb * math.cos(2 * math.pi * p)
            lo, hi = (edge, limb) if i < 16 else (-limb, -edge)
            left.append((cx + radius * lo, cy + radius * y))
            right.append((cx + radius * hi, cy + radius * y))
        points = ' '.join(f'{x:.2f},{y:.2f}' for x, y in left + right[::-1])
        parts.append(f'<polygon points="{points}" fill="#f5e8b1"/>')
    parts.append(f'<text x="{cx}" y="{cy + 48}" fill="#eef2fa" text-anchor="middle" font-family="sans-serif" font-size="13">{i:02} · {i}/32</text>')
parts.append('</svg>')
Path(__file__).with_name('phase-sequence.svg').write_text('\n'.join(parts) + '\n')
