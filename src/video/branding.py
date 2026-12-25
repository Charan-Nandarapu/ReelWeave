"""Configurable text overlays for rendered videos."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRANDING_FILE = ROOT / "config/branding.json"
DEFAULT_BRANDING = {
    "channel_name": "Your Channel",
    "tagline": "YOUR TOPIC • YOUR STYLE",
    "colors": {"accent": "#24C8D8", "dark": "#10253B"},
    "typography": {"font_name": "DejaVu Sans"},
    "captions": {"font_size": 6.5, "primary_colour": "&H00FFFFFF", "outline_colour": "&H00000000", "outline": 2, "shadow": 1, "alignment": 5},
    "watermark": {"enabled": True, "text": "Your Channel", "font_size": 24, "color": "0x24C8D8", "opacity": 0.9, "right_margin": 28, "bottom_margin": 48},
    "logo": {"enabled": False, "path": "data/assets/logo.png", "width": 112, "margin": 22, "opacity": 0.96},
    "tagline_overlay": {"enabled": True, "duration": 3.0, "font_size": 20, "top_margin": 88, "box_opacity": 0.78},
}


def load_branding_config():
    config = json.loads(json.dumps(DEFAULT_BRANDING))
    if BRANDING_FILE.exists():
        supplied = json.loads(BRANDING_FILE.read_text(encoding="utf-8"))
        for section, values in supplied.items():
            if isinstance(values, dict) and isinstance(config.get(section), dict):
                config[section].update(values)
            else:
                config[section] = values
    return config


def _escape_drawtext(value):
    return str(value).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def build_subtitle_filter(subtitle_file, branding):
    captions = branding["captions"]
    font_name = branding["typography"]["font_name"]
    escaped = str(subtitle_file).replace("\\", "\\\\").replace(":", "\\:")
    return (
        f"subtitles='{escaped}':force_style='FontName={font_name},"
        f"FontSize={captions['font_size']},PrimaryColour={captions['primary_colour']},"
        f"OutlineColour={captions['outline_colour']},BorderStyle=1,"
        f"Outline={captions['outline']},Shadow={captions['shadow']},"
        f"Alignment={captions['alignment']}'"
    )


def build_watermark_filter(branding):
    cfg = branding.get("watermark", {})
    if not cfg.get("enabled", False):
        return ""
    text = _escape_drawtext(cfg.get("text", branding.get("channel_name", "")))
    opacity = max(0.0, min(1.0, float(cfg.get("opacity", .9))))
    return (
        f",drawtext=text='{text}':fontcolor={cfg.get('color', '0x24C8D8')}@{opacity}:"
        f"fontsize={int(cfg.get('font_size', 24))}:"
        f"x=w-tw-{int(cfg.get('right_margin', 28))}:y=h-th-{int(cfg.get('bottom_margin', 48))}"
    )


def build_tagline_filter(branding):
    cfg = branding.get("tagline_overlay", {})
    if not cfg.get("enabled", False):
        return ""
    text = _escape_drawtext(branding.get("tagline", ""))
    colors = branding.get("colors", {})
    accent, dark = colors.get("accent", "#24C8D8"), colors.get("dark", "#10253B")
    duration = max(.1, float(cfg.get("duration", 3)))
    return (
        f",drawtext=text='{text}':fontcolor={accent}:fontsize={int(cfg.get('font_size', 20))}:"
        f"box=1:boxcolor={dark}@{max(0,min(1,float(cfg.get('box_opacity',.78))))}:boxborderw=12:"
        f"x=(w-text_w)/2:y={int(cfg.get('top_margin',88))}:enable='lt(t,{duration})'"
    )
