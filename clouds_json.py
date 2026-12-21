import json
from pathlib import Path

def write_json_nobom(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

def build_deferred_jsons(pack_root: Path):
    write_json_nobom(pack_root / "lighting" / "global.json", {
        "format_version": "1.26.0",
        "minecraft:lighting_settings": {
            "description": {"identifier": "mifjpn_pt_clouds:global_lighting"},
            "directional_lights": {
                "orbital": {
                    "sun": {
                        "illuminance": {
                            "0.0": 108000.0, "0.23": 18500.0, "0.27": 420.0,
                            "0.5": 0.0, "0.73": 420.0, "0.77": 18500.0, "1.0": 108000.0
                        },
                        "color": {
                            "0.0": [255, 247, 236, 255], "0.23": [255, 168, 96, 255],
                            "0.27": [214, 98, 62, 255], "0.5": [24, 34, 58, 255],
                            "0.73": [214, 98, 62, 255], "0.77": [255, 174, 104, 255],
                            "1.0": [255, 247, 236, 255]
                        },
                        "orbital_offset_degrees": 325.0
                    },
                    "moon": {"illuminance": 0.32, "color": [172, 198, 255, 255]}
                },
                "flash": {"illuminance": 18.0, "color": [215, 232, 255, 255]}
            },
            "ambient": {
                "illuminance": {"0.0": 0.24, "0.25": 0.09, "0.5": 0.025, "0.75": 0.09, "1.0": 0.24},
                "color": [146, 186, 255, 255]
            },
            "sky": {"intensity": 1.08},
            "point_lights": {
                "colors": {
                    "minecraft:torch": "#FF8538",
                    "minecraft:soul_torch": "#56D4FF",
                    "minecraft:lantern": "#FF8E42",
                    "minecraft:soul_lantern": "#56D4FF",
                    "minecraft:campfire": "#FF7C2E",
                    "minecraft:soul_campfire": "#52CEFF",
                    "minecraft:glowstone": "#FFBD6B",
                    "minecraft:shroomlight": "#FFA454",
                    "minecraft:sea_lantern": "#B8F2FF",
                    "minecraft:end_rod": "#F2ECFF",
                    "minecraft:lava": "#FF5E1A",
                    "minecraft:redstone_torch": "#FF2E1F"
                }
            }
        }
    })

    write_json_nobom(pack_root / "lighting" / "nether.json", {
        "format_version": "1.26.0",
        "minecraft:lighting_settings": {
            "description": {"identifier": "mifjpn_pt_clouds:nether_lighting"},
            "ambient": {"illuminance": 0.14, "color": [218, 96, 62, 255]}
        }
    })

    write_json_nobom(pack_root / "lighting" / "the_end.json", {
        "format_version": "1.26.0",
        "minecraft:lighting_settings": {
            "description": {"identifier": "mifjpn_pt_clouds:end_lighting"},
            "ambient": {"illuminance": 0.11, "color": [158, 128, 210, 255]}
        }
    })

    write_json_nobom(pack_root / "atmospherics" / "atmospherics.json", {
        "format_version": "1.21.40",
        "minecraft:atmosphere_settings": {
            "description": {"identifier": "mifjpn_pt_clouds:cobalt_dual_cloud_atmosphere"},
            "sky_zenith_color": {
                "0.0": [28, 78, 196, 255], "0.24": [38, 62, 134, 255],
                "0.5": [7, 13, 30, 255], "0.76": [38, 62, 134, 255], "1.0": [28, 78, 196, 255]
            },
            "sky_horizon_color": {
                "0.0": [158, 202, 248, 255], "0.24": [248, 144, 88, 255],
                "0.5": [18, 28, 52, 255], "0.76": [248, 150, 94, 255], "1.0": [158, 202, 248, 255]
            },
            "horizon_blend_stops": {"min": -0.06, "start": 0.0, "mie_start": 0.04, "max": 0.42},
            "rayleigh_strength": 1.18,
            "sun_mie_strength": 0.88,
            "moon_mie_strength": 0.35,
            "sun_glare_shape": 8.5
        }
    })

    write_json_nobom(pack_root / "color_grading" / "color_grading.json", {
        "format_version": "1.21.40",
        "minecraft:color_grading_settings": {
            "description": {"identifier": "mifjpn_pt_clouds:filmic_color_grading"},
            "color_grading": {
                "midtones": {"saturation": [1.05, 1.05, 1.05], "contrast": [1.03, 1.03, 1.03], "gamma": [1.00, 1.00, 1.01], "gain": [1.00, 1.00, 1.00]},
                "highlights": {"highlightsMin": 0.58, "saturation": [1.02, 1.02, 1.03], "contrast": [1.02, 1.02, 1.02], "gain": [1.01, 1.01, 1.02]},
                "shadows": {"shadowsMax": 0.22, "saturation": [1.03, 1.04, 1.06], "contrast": [1.02, 1.02, 1.02], "gain": [0.99, 1.00, 1.02]}
            },
            "tone_mapping": {"operator": "hable"}
        }
    })

    write_json_nobom(pack_root / "pbr" / "global.json", {
        "format_version": "1.21.40",
        "minecraft:pbr_fallback_settings": {
            "global": {"default_metalness_emissive_roughness": [0.0, 0.0, 0.82]},
            "actors": {"default_metalness_emissive_roughness": [0.0, 0.0, 0.76]},
            "blocks": {"default_metalness_emissive_roughness": [0.0, 0.0, 0.82]},
            "items": {"default_metalness_emissive_roughness": [0.0, 0.0, 0.72]}
        }
    })

    write_json_nobom(pack_root / "water" / "water.json", {
        "format_version": "1.21.40",
        "minecraft:water_settings": {
            "description": {"identifier": "mifjpn_pt_clouds:beer_lambert_water"},
            "particle_concentrations": {"cdom": 0.65, "chlorophyll": 0.32, "suspended_sediment": 0.08},
            "waves": {
                "enabled": True, "depth": 0.85, "direction_increment": 28.0,
                "frequency": 1.15, "frequency_scaling": 1.24, "mix": 0.38,
                "octaves": 12, "pull": 0.28, "sampleWidth": 0.22,
                "shape": 1.35, "speed": 1.15, "speed_scaling": 1.07
            },
            "caustics": {"enabled": True, "frame_length": 0.05, "power": 2, "scale": 0.95}
        }
    })

    write_json_nobom(pack_root / "fogs" / "default_fog_setting.json", {
        "format_version": "1.16.100",
        "minecraft:fog_settings": {
            "description": {"identifier": "mifjpn_pt_clouds:fog_default"},
            "distance": {
                "air": {"fog_start": 0.62, "fog_end": 1.0, "fog_color": "#9ECAF8", "render_distance_type": "render"},
                "water": {"fog_start": 2.0, "fog_end": 44.0, "fog_color": "#268CD9", "render_distance_type": "fixed"},
                "weather": {"fog_start": 0.18, "fog_end": 0.78, "fog_color": "#6E829E", "render_distance_type": "render"}
            },
            "volumetric": {
                "density": {
                    "air": {"max_density": 0.014, "zero_density_height": 340.0, "max_density_height": 52.0},
                    "water": {"max_density": 0.085, "uniform": True},
                    "weather": {"max_density": 0.048, "uniform": True}
                },
                "media_coefficients": {
                    "air": {"scattering": [0.016, 0.022, 0.036], "absorption": [0.001, 0.001, 0.0005]},
                    "water": {"scattering": [0.015, 0.055, 0.085], "absorption": [0.150, 0.045, 0.015]}
                }
            }
        }
    })

    write_json_nobom(pack_root / "fogs" / "hell_fog_setting.json", {
        "format_version": "1.16.100",
        "minecraft:fog_settings": {
            "description": {"identifier": "mifjpn_pt_clouds:fog_nether"},
            "distance": {"air": {"fog_start": 0.12, "fog_end": 0.85, "fog_color": "#5C1B12", "render_distance_type": "render"}}
        }
    })

    write_json_nobom(pack_root / "fogs" / "the_end_fog_setting.json", {
        "format_version": "1.16.100",
        "minecraft:fog_settings": {
            "description": {"identifier": "mifjpn_pt_clouds:fog_the_end"},
            "distance": {"air": {"fog_start": 0.35, "fog_end": 0.96, "fog_color": "#160D26", "render_distance_type": "render"}}
        }
    })

    write_json_nobom(pack_root / "biomes_client.json", {
        "biomes": {
            "default": {
                "water_surface_color": "#268CD9",
                "water_surface_transparency": 0.62,
                "water_fog_color": "#1864A8",
                "water_fog_distance": 44,
                "fog_identifier": "mifjpn_pt_clouds:fog_default"
            },
            "hell": {"fog_identifier": "mifjpn_pt_clouds:fog_nether"},
            "nether_wastes": {"fog_identifier": "mifjpn_pt_clouds:fog_nether"},
            "the_end": {"fog_identifier": "mifjpn_pt_clouds:fog_the_end"}
        }
    })
