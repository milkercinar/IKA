"""Procedural, tileable surface textures for the simulation-only rough-terrain world (R17 colour, 2026-12-07).

Owner (2026-12-07): the coloured map looked "meaningless": every surface of the generated world was one flat
colour with a sun highlight, so the colorizer could only paint beige with moving bright spots. These textures give
the camera images natural-looking, matte detail (soil grain, pebbles, dry tufts, bark, foliage, concrete) so that
the colorization can be judged. Appearance only: placeholders, not a site survey; geometry is unchanged.

Deterministic: the same name/size/seed gives byte-identical PNGs (numpy FFT noise + zlib, no image library).
"""

import struct
import zlib

import numpy as np

TEXTURE_MODEL = "ika_textures"


def _noise(rng, px, scale_px, aniso=(1.0, 1.0)):
    """Tileable smooth noise (zero mean, unit std): white noise low-passed in the frequency domain (periodic)."""
    f = np.fft.fftfreq(px)
    fy, fx = np.meshgrid(f * aniso[0], f * aniso[1], indexing="ij")
    k = np.exp(-((fx * fx + fy * fy) * (scale_px ** 2)) * 2.0 * np.pi ** 2)
    n = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((px, px))) * k))
    return (n - n.mean()) / (n.std() + 1e-12)


def _fbm(rng, px, scales, weights, aniso=(1.0, 1.0)):
    out = np.zeros((px, px))
    for s, w in zip(scales, weights):
        out += w * _noise(rng, px, s, aniso)
    return out / (np.sqrt(np.sum(np.square(weights))) + 1e-12)


def _blobs(rng, px, count, r_min, r_max):
    """Tileable soft round spots (pebbles, tufts): (px, px) in 0..1 (each spot drawn in its own wrapped window)."""
    out = np.zeros((px, px))
    for _ in range(count):
        cx, cy, r = rng.uniform(0, px), rng.uniform(0, px), rng.uniform(r_min, r_max)
        k = int(np.ceil(r)) + 1
        xs = np.arange(int(cx) - k, int(cx) + k + 1)
        ys = np.arange(int(cy) - k, int(cy) + k + 1)
        d = np.hypot(xs[None, :] - cx, ys[:, None] - cy)
        ix, iy = np.ix_(ys % px, xs % px)
        out[ix, iy] = np.maximum(out[ix, iy], np.clip(1.0 - d / r, 0.0, 1.0))
    return out


def _mix(base, other, a):
    return base * (1.0 - a[..., None]) + np.asarray(other, float) * a[..., None]


def texture(name: str, base_rgb, px: int = 512, seed: int = 0) -> np.ndarray:
    """(px, px, 3) uint8 texture for a world material; base_rgb is the material's mean colour (0..1)."""
    rng = np.random.default_rng(abs(hash_name(name)) + seed)
    base = np.asarray(base_rgb, float)
    area = (px / 512.0) ** 2                       # spot counts per 512 x 512 pixels (same density at any size)
    img = np.tile(base, (px, px, 1))
    if name in ("ground", "plateau", "ramp", "soil", "mud"):
        light = _fbm(rng, px, (px / 6, px / 24, px / 96, px / 300), (0.5, 0.7, 0.6, 0.4))
        img = img * (1.0 + 0.08 * light[..., None])
        hue = _noise(rng, px, px / 8)                                  # warmer / greyer patches
        img = img + 0.03 * hue[..., None] * np.array([0.8, 0.5, 0.1])
        pebbles = _blobs(rng, px, int((90 if name != "mud" else 40) * area), 1.5, 4.5)
        img = _mix(img, base * 0.62, np.clip(pebbles * 1.6, 0, 1) * 0.8)
        light_stones = _blobs(rng, px, int((60) * area), 1.0, 3.0)
        img = _mix(img, np.minimum(base * 1.35, 1.0), np.clip(light_stones * 1.6, 0, 1) * 0.7)
        if name in ("ground", "plateau"):                                   # sparse dry tufts
            tufts = _blobs(rng, px, int((18) * area), 6.0, 14.0) * (_noise(rng, px, 2.0) > 0.3)
            img = _mix(img, (0.50, 0.50, 0.28), np.clip(tufts * 1.4, 0, 1) * 0.6)
        if name in ("ground", "plateau", "ramp", "soil"):
            # map-scale detail (EXP_COLOR_017 live check): the spots above are 1-5 cm at the default 4 m tile and
            # average out in the 5 cm colour voxels; stones of ~4-12 cm and dry tufts of ~6-14 cm stay visible.
            s = px / 1024.0
            for shade, count in ((0.55, 5), (0.72, 6), (1.3, 5)):          # dark, mid and pale stones
                stones = np.clip(_blobs(rng, px, int(count * area), 10.0 * s, 30.0 * s) * 3.0, 0, 1)
                img = _mix(img, np.minimum(base * shade, 1.0), stones * 0.85)
            if name in ("ground", "plateau"):
                big = _blobs(rng, px, int(7 * area), 15.0 * s, 35.0 * s)
                big = np.clip(big * 2.5, 0, 1) * (0.6 + 0.4 * (_noise(rng, px, 1.5) > -0.2))
                img = _mix(img, (0.47, 0.46, 0.26), big * 0.75)
        if name == "mud":
            wet = np.clip(_noise(rng, px, px / 10) - 0.4, 0, 1)
            img = img * (1.0 - 0.35 * wet[..., None])
    elif name == "gravel":
        img = img * (1.0 + 0.06 * _noise(rng, px, px / 20)[..., None])
        for shade, count, r0, r1 in ((0.65, 500, 2.0, 5.0), (1.25, 400, 1.5, 4.0), (0.85, 300, 3.0, 7.0)):
            img = _mix(img, np.minimum(base * shade, 1.0), _blobs(rng, px, int((count) * area), r0, r1) ** 0.6 * 0.9)
    elif name == "grass":
        blades = _fbm(rng, px, (1.2, 3.0), (1.0, 0.6), aniso=(1.0, 0.15))
        img = img * (1.0 + 0.22 * blades[..., None] + 0.12 * _noise(rng, px, px / 10)[..., None])
        dry = np.clip(_noise(rng, px, px / 12) - 0.8, 0, 1)
        img = _mix(img, (0.55, 0.52, 0.30), np.clip(dry * 2.0, 0, 1) * 0.7)
    elif name == "leaves":
        clumps = _fbm(rng, px, (px / 16, px / 48, 3.0), (1.0, 0.8, 0.5))
        img = img * (1.0 + 0.28 * clumps[..., None])
        img = img + 0.03 * _noise(rng, px, px / 6)[..., None] * np.array([0.6, 1.0, -0.4])
    elif name == "bark":
        streaks = _fbm(rng, px, (2.0, 6.0, 20.0), (1.0, 0.7, 0.5), aniso=(0.08, 1.0))
        img = img * (1.0 + 0.25 * streaks[..., None])
    elif name == "rock":
        grain = _fbm(rng, px, (px / 10, px / 40, 2.0), (1.0, 0.6, 0.5))
        img = img * (1.0 + 0.14 * grain[..., None])
        img = _mix(img, base * 0.7, _blobs(rng, px, int((200) * area), 1.0, 3.0) * 0.6)
    else:                                                                   # stair, step, wall: concrete
        grain = _fbm(rng, px, (px / 8, px / 40, 1.5), (0.6, 0.5, 0.6))
        img = img * (1.0 + 0.07 * grain[..., None])
    return np.clip(np.round(img * 255.0), 0, 255).astype(np.uint8)


def hash_name(name: str) -> int:
    """Stable small integer for a name (Python's hash() is salted per process)."""
    return int.from_bytes(zlib.crc32(name.encode("utf-8")).to_bytes(4, "big"), "big")


def png_bytes(img: np.ndarray) -> bytes:
    """Minimal deterministic RGB PNG encoder."""
    h, w, _ = img.shape
    raw = b"".join(b"\x00" + img[y].tobytes() for y in range(h))

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def material_xml(name: str) -> str:
    """Matte PBR material with the texture of `name` (the colour lives in the texture; no specular highlight)."""
    return ("<material><ambient>1 1 1 1</ambient><diffuse>1 1 1 1</diffuse><specular>0 0 0 1</specular>"
            f"<pbr><metal><albedo_map>model://{TEXTURE_MODEL}/materials/textures/{name}.png</albedo_map>"
            "<roughness>1.0</roughness><metalness>0.0</metalness></metal></pbr></material>")
