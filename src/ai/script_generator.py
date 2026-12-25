"""Generate a structured short-form script from operator-reviewed facts."""
import argparse,json,os,random,time
from pathlib import Path
import requests
from src.video.storyboard import normalize_storyboard
ROOT=Path(__file__).resolve().parents[2]; OLLAMA_URL=os.getenv("OLLAMA_URL","http://localhost:11434/api/chat"); MODEL=os.getenv("OLLAMA_MODEL","qwen2.5:3b"); REQUEST_TIMEOUT=int(os.getenv("OLLAMA_REQUEST_TIMEOUT","600")); MAX_ATTEMPTS=3
def generate_script(topic,facts,duration=60,output_file=None):
    if not topic or not facts: raise ValueError("A topic and at least one reviewed fact are required.")
    facts_text="\n".join(f"- {fact}" for fact in facts)
    prompt=f"""Create an engaging fact-based short-form video script.\nTopic: {topic}\nMaximum narration duration: {duration} seconds\nUse ONLY these operator-reviewed facts:\n{facts_text}\nPreserve qualifications and context. Do not invent statistics, studies, names, dates, causes, outcomes or claims. Use a responsible hook and no filler. Create 4–6 scenes with exact consecutive narration excerpts and specific visual queries. Visuals may be literal, comparative or metaphorical, but must support the narration and not mislead.\nReturn valid JSON with exactly these fields: {{\"title\":\"Short title\",\"hook\":\"Opening hook\",\"voiceover\":\"Complete narration\",\"on_screen_text\":[\"Text\"],\"caption\":\"Caption\",\"hashtags\":[\"#topic\"],\"fact_check_notes\":[\"Review note\"],\"visual_storyboard\":[{{\"narration\":\"Exact narration excerpt\",\"visual_query\":\"Visual description\",\"visual_type\":\"video\"}}]}}"""
    payload={"model":MODEL,"messages":[{"role":"system","content":"You are a careful short-form video writer. Use only supplied facts. Return valid JSON with coherent narration-aligned scenes."},{"role":"user","content":prompt}],"format":"json","stream":False,"options":{"temperature":.2,"num_ctx":4096,"num_predict":2048}}
    response=None
    for attempt in range(MAX_ATTEMPTS):
        try:
            response=requests.post(OLLAMA_URL,json=payload,timeout=(30,REQUEST_TIMEOUT))
            if response.status_code in {429,500,502,503,504}:
                status=response.status_code; response.close()
                if attempt==MAX_ATTEMPTS-1: raise RuntimeError(f"Ollama returned HTTP {status} after retries.")
                time.sleep(min(45,5*2**attempt)+random.uniform(0,2)); continue
            response.raise_for_status(); break
        except (requests.Timeout,requests.ConnectionError) as error:
            if attempt==MAX_ATTEMPTS-1: raise RuntimeError(f"Ollama request failed after retries: {error}") from error
            time.sleep(min(45,5*2**attempt)+random.uniform(0,2))
    try: result=json.loads(response.json().get("message",{}).get("content",""))
    finally: response.close()
    required={"title","hook","voiceover","on_screen_text","caption","hashtags","fact_check_notes"}
    missing=required-result.keys()
    if missing: raise ValueError(f"Model output is missing fields: {sorted(missing)}")
    if isinstance(result["voiceover"],list): result["voiceover"]=" ".join(result["voiceover"])
    if not isinstance(result["voiceover"],str) or not result["voiceover"].strip(): raise ValueError("Voiceover must be a non-empty string.")
    result["visual_storyboard"]=normalize_storyboard(result["voiceover"],result.get("visual_storyboard"))
    output=Path(output_file or ROOT/"data/output/generated_script.json")
    if not output.is_absolute(): output=ROOT/output
    output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    return result
if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--topic",required=True); parser.add_argument("--fact",action="append",required=True); parser.add_argument("--duration",type=int,default=60); parser.add_argument("--output",default="data/output/generated_script.json"); args=parser.parse_args()
    print(json.dumps(generate_script(args.topic,args.fact,args.duration,args.output),indent=2,ensure_ascii=False))
