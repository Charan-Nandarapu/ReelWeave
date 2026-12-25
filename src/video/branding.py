"""Configurable text overlays for rendered videos."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; BRANDING_FILE=ROOT/"config/branding.json"
DEFAULT_BRANDING={"channel_name":"Your Channel","tagline":"YOUR TOPIC • YOUR STYLE","colors":{"accent":"#24C8D8","dark":"#10253B"},"typography":{"font_name":"DejaVu Sans"},"captions":{"font_size":6.5,"primary_colour":"&H00FFFFFF","outline_colour":"&H00000000","outline":2,"shadow":1,"alignment":5},"watermark":{"enabled":True,"text":"Your Channel","font_size":24,"color":"0x24C8D8","opacity":.9,"right_margin":28,"bottom_margin":48},"logo":{"enabled":False,"path":"data/assets/logo.png","width":112,"margin":22,"opacity":.96},"tagline_overlay":{"enabled":True,"duration":3.0,"font_size":20,"top_margin":88,"box_opacity":.78}}
def load_branding_config():
    config=json.loads(json.dumps(DEFAULT_BRANDING))
    if BRANDING_FILE.exists():
        supplied=json.loads(BRANDING_FILE.read_text(encoding="utf-8"))
        for section,values in supplied.items():
            if isinstance(values,dict) and isinstance(config.get(section),dict): config[section].update(values)
            else: config[section]=values
    return config
def _escape(v): return str(v).replace("\\","\\\\").replace(":","\\:").replace("'","\\'")
def build_subtitle_filter(subtitle_file,branding):
    c=branding["captions"]; font=branding["typography"]["font_name"]; path=str(subtitle_file).replace("\\","\\\\").replace(":","\\:")
    return f"subtitles='{path}':force_style='FontName={font},FontSize={c['font_size']},PrimaryColour={c['primary_colour']},OutlineColour={c['outline_colour']},BorderStyle=1,Outline={c['outline']},Shadow={c['shadow']},Alignment={c['alignment']}'"
def build_watermark_filter(branding):
    c=branding.get("watermark",{})
    if not c.get("enabled",False): return ""
    return f",drawtext=text='{_escape(c.get('text',branding.get('channel_name','')))}':fontcolor={c.get('color','0x24C8D8')}@{max(0,min(1,float(c.get('opacity',.9))))}:fontsize={int(c.get('font_size',24))}:x=w-tw-{int(c.get('right_margin',28))}:y=h-th-{int(c.get('bottom_margin',48))}"
def build_tagline_filter(branding):
    c=branding.get("tagline_overlay",{})
    if not c.get("enabled",False): return ""
    colors=branding.get("colors",{})
    return f",drawtext=text='{_escape(branding.get('tagline',''))}':fontcolor={colors.get('accent','#24C8D8')}:fontsize={int(c.get('font_size',20))}:box=1:boxcolor={colors.get('dark','#10253B')}@{max(0,min(1,float(c.get('box_opacity',.78))))}:boxborderw=12:x=(w-text_w)/2:y={int(c.get('top_margin',88))}:enable='lt(t,{max(.1,float(c.get('duration',3)))})'"
