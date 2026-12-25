import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRANDING_FILE = ROOT / "config" / "branding.json"

DEFAULT_BRANDING = {
    "channel_name": "NextByte",
    "tagline": "AI • TECH • TOOLS • TIPS",
    "colors": {"light": "#E8F2F1", "aqua": "#96CAD3", "blue": "#437B98", "navy": "#1D3F5A"},
    "typography": {"font_name": "DejaVu Sans"},
    "captions": {
        "font_size": 6.5, "primary_colour": "&H00FFFFFF",
        "outline_colour": "&H00000000", "outline": 2, "shadow": 1, "alignment": 5,
    },
    "watermark": {
        "enabled": True, "text": "NextByte", "font_size": 24,
        "color": "0x96CAD3", "opacity": 0.9, "right_margin": 28, "bottom_margin": 48,
    },
    "logo": {"enabled": True, "path": "data/assets/nextbyte_mascot_overlay.png", "width": 112, "margin": 22, "opacity": 0.96},
    "tagline_overlay": {"enabled": True, "duration": 3.0, "font_size": 20, "top_margin": 88, "box_opacity": 0.78},
}


def load_branding_config():
    """Load channel branding, falling back to safe defaults when unavailable."""
    config = json.loads(json.dumps(DEFAULT_BRANDING))
    if not BRANDING_FILE.exists():
        return config
    supplied = json.loads(BRANDING_FILE.read_text(encoding="utf-8"))
    for section, values in supplied.items():
        if isinstance(values, dict) and isinstance(config.get(section), dict):
            config[section].update(values)
        else:
            config[section] = values
    return config


def build_subtitle_filter(subtitle_file, branding):
    captions = branding["captions"]
    font_name = branding["typography"]["font_name"]
    return (
        f"subtitles='{subtitle_file}':"
        "force_style='"
        f"FontName={font_name},FontSize={captions['font_size']},"
        f"PrimaryColour={captions['primary_colour']},"
        f"OutlineColour={captions['outline_colour']},BorderStyle=1,"
        f"Outline={captions['outline']},Shadow={captions['shadow']},"
        f"Alignment={captions['alignment']}'"
    )


def build_watermark_filter(branding):
    watermark = branding.get("watermark", {})
    if not watermark.get("enabled", False):
        return ""
    text = str(watermark.get("text", branding["channel_name"]))
    text = text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    opacity = max(0.0, min(1.0, float(watermark.get("opacity", 0.9))))
    return (
        f",drawtext=text='{text}':fontcolor={watermark.get('color', '0x96CAD3')}@{opacity}:"
        f"fontsize={int(watermark.get('font_size', 24))}:"
        f"x=w-tw-{int(watermark.get('right_margin', 28))}:"
        f"y=h-th-{int(watermark.get('bottom_margin', 48))}"
    )


def build_tagline_filter(branding):
    settings = branding.get("tagline_overlay", {})
    if not settings.get("enabled", False):
        return ""
    text = str(branding.get("tagline", "")).replace("'", "\\'")
    colors = branding.get("colors", {})
    aqua = colors.get("aqua", "#96CAD3")
    navy = colors.get("navy", "#1D3F5A")
    duration = max(0.1, float(settings.get("duration", 3.0)))
    size = int(settings.get("font_size", 20))
    top = int(settings.get("top_margin", 88))
    box_opacity = max(0.0, min(1.0, float(settings.get("box_opacity", 0.78))))
    return (
        f",drawtext=text='{text}':fontcolor={aqua}:fontsize={size}:"
        f"box=1:boxcolor={navy}@{box_opacity}:boxborderw=12:"
        f"x=(w-text_w)/2:y={top}:enable='lt(t,{duration})'"
    )
