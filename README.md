# Mifjpn-PT Clouds — Bedrock Shader Module

![Bedrock](https://img.shields.io/badge/Bedrock_Edition-26.0%2B-0078D4?style=flat-square)
![Engine](https://img.shields.io/badge/min__engine__version-1.26.0-1f6feb?style=flat-square)
![Pipeline](https://img.shields.io/badge/RenderDragon-Vibrant_Visuals-8957e5?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-2ea043?style=flat-square)

Standalone **Dual-Layer Cloud Shell & Cobalt Ozone Atmosphere Shader Module (`Mifjpn-PT-Clouds-Bedrock-Shader.mcpack`)** ported from [Mifjpn-PT-Clouds](https://github.com/mifjpn/Mifjpn-PT-Clouds) optical constants for **Minecraft Bedrock Edition 26.0+** (`min_engine_version: 1.26.0`, Windows Desktop & Mobile ARM).

Java版 [Mifjpn-PT-Clouds](https://github.com/mifjpn/Mifjpn-PT-Clouds)（高度320m・22km球殻積雲層＋高度2400m巻雲層＋コバルトオゾン大気散乱）の光学定数を統合版 **Minecraft Bedrock Edition 26.0+**（RenderDragon / Vibrant Visuals）向けに移植した、外部ブロックテクスチャや音声を含まない純粋なシェーダーモジュールです。

---

## Key Features / 主な特徴

* **Dual-Layer Spherical Cloud Architecture (320 m Cumulus + 2400 m Cirrus)**
  * **320 m Spherical Cumulus Shell**: 22 km planetary shell ray-intersection with Beer-Powder self-shadowing, Henyey-Greenstein silver lining, and cobalt ambient cloud-base bounce.
  * **2400 m Domain-Warped Cirrus Shell**: High-altitude ice-crystal streaks composited over analytical Chapman + Cobalt Ozone sky transmittance.
* **Vibrant Visuals / Deferred Pipeline (JSON)**
  * Time-of-day directional, ambient & point-light color temperatures (`format_version: 1.26.0`, `orbital_offset_degrees: 325.0` / `-35.0°`, torch `#FF8538`).
  * Hable / Filmic color grading (`VIBRANCE = 0.05`) & default PBR roughness fallbacks.
  * Beer-Lambert water absorption (`#268CD9`), 12-octave wave spectrum, caustics, and dimension volumetric fogs.
* **Procedural Environment Synthesis (Forward / Mobile Fallback)**
  * 6-face dual-cloud sky cubemap, torus-periodic `clouds.png`, limb-darkened sun with corona, 8-phase moon atlas, and domain-warped End nebula synthesized directly from `NumPy` + `Pillow`.

---

## Architecture / モジュール構成

| Path | Description |
| :--- | :--- |
| **`Mifjpn-PT-Clouds-Bedrock-Shader.mcpack`** | Compiled Bedrock 26.0+ shader & dual-cloud atmosphere package |
| `Mifjpn-PT-Clouds-Bedrock-Shader/` | Unpacked RenderDragon JSONs & synthesized environment assets |
| `clouds_sky.py` | Chapman + Cobalt Ozone transmittance & 320m/2400m spherical shell cloud solver |
| `clouds_textures.py` | 6-face cubemap, seamless torus `clouds.png`, sun, 8-phase moon, End nebula & icon generator |
| `clouds_json.py` | Bedrock 26.0+ (`1.26.0`) lighting, atmosphere, Hable grading, Beer-Lambert water & volumetric fogs |
| `build_pt_clouds_addon.py` | Clean build & `.mcpack` packaging orchestrator |

---

## Installation & Load Order / 導入と推奨ロード順

Import `Mifjpn-PT-Clouds-Bedrock-Shader.mcpack` into Minecraft Bedrock Edition 26.0+ and arrange **Active Resource Packs** from top to bottom:
（`.mcpack` を開いて統合版へインポートし、リソースパック画面で**上から順**に配置してください。単層標準版 `Mifjpn-PT-Bedrock-Shader` とは切り替えて使用します）

1. **`Mifjpn-PT-Clouds-Bedrock-Shader.mcpack`** — *Dual-layer clouds, cobalt atmosphere, lighting & water shader*
2. **`Mifjpn-x128-FastLeaves.mcpack`** *(or x64 FastLeaves, optional)*
3. **`Mifjpn-x128-Texture.mcpack`** *(or x64 base PBR texture pack)*

---

## License

MIT License
