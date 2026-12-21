import warnings
from pathlib import Path
import numpy as np
from PIL import Image

warnings.filterwarnings("ignore", category=UserWarning, module="PIL")

SUN_ALT_DEG = 26.0
SUN_AZ_DEG = -35.0
RAYLEIGH_BETA = np.array([5.8e-6, 13.5e-6, 33.1e-6], dtype=np.float32)
OZONE_BETA = np.array([3.42e-6, 3.18e-6, 0.14e-6], dtype=np.float32)
MIE_BETA = 2.1e-5

R_PLANET = 6371000.0
CUMULUS_ALT = 320.0
CUMULUS_MAX_DIST = 22000.0
CIRRUS_ALT = 2400.0

def make_gauss_kernel_1d(sigma: float) -> np.ndarray:
    if sigma <= 0.0:
        return np.array([1.0], dtype=np.float32)
    r = max(1, int(np.ceil(sigma * 2.5)))
    x = np.arange(-r, r + 1, dtype=np.float32)
    k = np.exp(-0.5 * (x / sigma) ** 2)
    return (k / np.sum(k)).astype(np.float32)

def blur_2d_pad(arr: np.ndarray, sigma: float, wrap: bool = True) -> np.ndarray:
    arr3 = np.atleast_3d(arr.astype(np.float32))
    kernel = make_gauss_kernel_1d(sigma)
    r = len(kernel) // 2
    if r == 0:
        return arr3
    h, w, c = arr3.shape
    mode = "wrap" if wrap else "edge"
    px = np.pad(arr3, pad_width=((0, 0), (r, r), (0, 0)), mode=mode)
    ox = np.zeros((h, w, c), dtype=np.float32)
    for i, wt in enumerate(kernel):
        ox += wt * px[:, i:i + w, :]
    py = np.pad(ox, pad_width=((r, r), (0, 0), (0, 0)), mode=mode)
    oy = np.zeros((h, w, c), dtype=np.float32)
    for i, wt in enumerate(kernel):
        oy += wt * py[i:i + h, :, :]
    return oy

def hable_partial(x: np.ndarray) -> np.ndarray:
    A, B, C, D, E, F = 0.15, 0.50, 0.10, 0.20, 0.02, 0.30
    return ((x * (A * x + C * B) + D * E) / (x * (A * x + B) + D * F)) - E / F

def filmic_tonemap_srgb(hdr: np.ndarray, exposure: float = 1.08, vibrance: float = 0.05) -> np.ndarray:
    v = np.maximum(hdr * exposure, 0.0)
    white_scale = 1.0 / hable_partial(np.array(11.2, dtype=np.float32))
    mapped = np.clip(hable_partial(v * 2.0) * white_scale, 0.0, 1.0)
    luma = mapped[..., 0:1] * 0.2126 + mapped[..., 1:2] * 0.7152 + mapped[..., 2:3] * 0.0722
    sat = np.max(mapped, axis=-1, keepdims=True) - np.min(mapped, axis=-1, keepdims=True)
    mapped = np.clip(luma + (mapped - luma) * (1.0 + vibrance * (1.0 - sat)), 0.0, 1.0)
    return np.power(mapped, 1.0 / 2.2)

def sun_direction() -> np.ndarray:
    alt = np.deg2rad(SUN_ALT_DEG)
    az = np.deg2rad(SUN_AZ_DEG)
    d = np.array([np.cos(alt) * np.sin(az), np.sin(alt), np.cos(alt) * np.cos(az)], dtype=np.float32)
    return d / np.linalg.norm(d)

def hash2(ix: np.ndarray, iy: np.ndarray, seed: int) -> np.ndarray:
    n = (ix * 73856093) ^ (iy * 19349663) ^ (seed * 83492791)
    n = (n ^ (n >> 13)) * 1274126177
    n = (n ^ (n >> 16)) & 0x7FFFFFFF
    return n.astype(np.float32) / 2147483647.0

def value_noise_2d(x: np.ndarray, y: np.ndarray, seed: int, period: int = 0) -> np.ndarray:
    xi = np.floor(x).astype(np.int64)
    yi = np.floor(y).astype(np.int64)
    xf = (x - np.floor(x)).astype(np.float32)
    yf = (y - np.floor(y)).astype(np.float32)
    u = xf * xf * (3.0 - 2.0 * xf)
    v = yf * yf * (3.0 - 2.0 * yf)
    if period > 0:
        x0, x1 = np.mod(xi, period), np.mod(xi + 1, period)
        y0, y1 = np.mod(yi, period), np.mod(yi + 1, period)
    else:
        x0, x1 = xi, xi + 1
        y0, y1 = yi, yi + 1
    c00, c10 = hash2(x0, y0, seed), hash2(x1, y0, seed)
    c01, c11 = hash2(x0, y1, seed), hash2(x1, y1, seed)
    return (c00 * (1.0 - u) + c10 * u) * (1.0 - v) + (c01 * (1.0 - u) + c11 * u) * v

def fbm_2d(x: np.ndarray, y: np.ndarray, octaves: int = 5, seed: int = 17, period: int = 0) -> np.ndarray:
    val = np.zeros_like(x, dtype=np.float32)
    amp, freq, p = 0.5, 1.0, period
    for i in range(octaves):
        val += amp * value_noise_2d(x * freq, y * freq, seed + i * 31, period=p)
        freq *= 2.0
        amp *= 0.5
        p = p * 2 if p > 0 else 0
    return val

def sphere_shell_dist(dy: np.ndarray, alt_m: float) -> np.ndarray:
    b = R_PLANET * dy
    c = -(2.0 * R_PLANET * alt_m + alt_m * alt_m)
    return -b + np.sqrt(np.maximum(b * b - c, 0.0))

def render_sky_and_dual_clouds(dirs: np.ndarray) -> np.ndarray:
    sdir = sun_direction()
    dx, dy, dz = dirs[..., 0], dirs[..., 1], dirs[..., 2]
    mu = dx * sdir[0] + dy * sdir[1] + dz * sdir[2]

    zenith_cos = np.clip(dy, -0.25, 1.0)
    airmass = 1.0 / (np.maximum(zenith_cos, 0.035) + 0.15 * np.power(np.maximum(zenith_cos + 0.08, 0.01), -0.8))
    hr, hm, ho = 8400.0, 1250.0, 14000.0
    tau = (
        RAYLEIGH_BETA[None, None, :] * (hr * airmass[..., None])
        + OZONE_BETA[None, None, :] * (ho * airmass[..., None] * 1.25)
        + MIE_BETA * (hm * airmass[..., None])
    )
    trans = np.exp(-np.clip(tau, 0.0, 16.0))
    phase_r = (3.0 / (16.0 * np.pi)) * (1.0 + mu * mu)
    g = 0.78
    phase_m = (1.0 - g * g) / (4.0 * np.pi * np.power(1.0 + g * g - 2.0 * g * mu, 1.5))

    sun_irr = np.array([1.35, 1.27, 1.18], dtype=np.float32) * 15.5
    inscatter = RAYLEIGH_BETA[None, None, :] * (hr * phase_r[..., None]) * 1.28 + MIE_BETA * (hm * phase_m[..., None]) * 0.22
    sky_hdr = sun_irr * inscatter * (1.0 - trans) / np.maximum(tau, 1e-5)
    sky_hdr += np.exp(-np.abs(dy) * 7.5)[..., None] * np.array([0.42, 0.56, 0.82], dtype=np.float32)

    ground_t = np.clip(-dy * 4.5, 0.0, 1.0)[..., None]
    sky_hdr = sky_hdr * (1.0 - ground_t) + np.array([0.10, 0.19, 0.34], dtype=np.float32) * ground_t
    above = dy > 0.004

    t_cir = sphere_shell_dist(np.maximum(dy, 0.004), CIRRUS_ALT)
    cx_hi, cz_hi = dx * t_cir * 0.00028, dz * t_cir * 0.00028
    warp_hi = fbm_2d(cx_hi * 0.7 + 4.2, cz_hi * 0.7 - 1.9, octaves=3, seed=91)
    streaks = fbm_2d(cx_hi * 2.4 + warp_hi * 1.8, cz_hi * 0.65 - warp_hi * 0.9, octaves=4, seed=131)
    cir_d = np.where(above, np.clip((streaks - 0.56) * 2.5, 0.0, 1.0) * np.exp(-t_cir / 55000.0), 0.0)
    cir_col = np.array([1.15, 1.18, 1.26], dtype=np.float32) * (0.65 + 0.55 * np.power(np.clip(mu * 0.5 + 0.5, 0.0, 1.0), 3.0))[..., None]
    sky_hdr = sky_hdr * (1.0 - cir_d[..., None] * 0.48) + cir_col * (cir_d[..., None] * 0.48)

    t_cum = sphere_shell_dist(np.maximum(dy, 0.004), CUMULUS_ALT)
    dist_fade = np.clip(1.0 - (t_cum / CUMULUS_MAX_DIST) ** 2, 0.0, 1.0)
    ux, uz = dx * t_cum * 0.00085, dz * t_cum * 0.00085
    base_n = fbm_2d(ux, uz, octaves=5, seed=41)
    det_n = fbm_2d(ux * 3.1 + 11.3, uz * 3.1 - 7.7, octaves=4, seed=79)
    billow = base_n * 0.76 + (1.0 - np.abs(det_n * 2.0 - 1.0)) * 0.24
    cum_cov = np.where(above & (t_cum < CUMULUS_MAX_DIST), np.clip((billow - 0.50) * 3.4, 0.0, 1.0) * dist_fade, 0.0)

    sun_sample = fbm_2d(ux + sdir[0] * 0.32, uz + sdir[2] * 0.32, octaves=4, seed=41)
    thick = np.clip((sun_sample - 0.47) * 2.8, 0.0, 1.2)
    beer_powder = np.exp(-thick * 1.45) * (1.0 - 0.45 * np.exp(-thick * 3.2))
    hg_silver = 0.35 + 1.15 * np.power(np.clip(mu, 0.0, 1.0), 6.0)

    lit_col = np.array([1.42, 1.35, 1.26], dtype=np.float32) * (0.45 + 0.85 * beer_powder[..., None] + hg_silver[..., None] * 0.35)
    amb_base = np.array([0.28, 0.40, 0.62], dtype=np.float32)
    cum_hdr = amb_base * (1.0 - beer_powder[..., None] * 0.65) + lit_col * 0.78

    aerial = np.exp(-t_cum / 14500.0)[..., None]
    cum_hdr = sky_hdr * (1.0 - aerial) + cum_hdr * aerial
    cum_a = np.clip(cum_cov * 0.94, 0.0, 0.94)[..., None]
    return filmic_tonemap_srgb(sky_hdr * (1.0 - cum_a) + cum_hdr * cum_a, exposure=1.08, vibrance=0.05)
