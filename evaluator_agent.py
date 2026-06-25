from dotenv import load_dotenv
import os
import json
from anthropic import Anthropic

load_dotenv()
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

MODEL = "claude-sonnet-4-6"


def format_raw_data(data):
    lines = []
    for key in ["team_a", "team_b"]:
        team = data[key]
        wins = sum(1 for m in team["matches"] if m["result"] == "W")
        draws = sum(1 for m in team["matches"] if m["result"] == "D")
        losses = sum(1 for m in team["matches"] if m["result"] == "L")
        scored = sum(m["scored"] for m in team["matches"])
        conceded = sum(m["conceded"] for m in team["matches"])
        n = len(team["matches"])
        
        lines.append(
            f"{team['name']}: {n} maç, {wins}G-{draws}B-{losses}M, "
            f"attığı {scored} (ort {scored/n:.2f}), "
            f"yediği {conceded} (ort {conceded/n:.2f})"
        )
    return "\n".join(lines)


def evaluate_prediction(data, prediction_text):
    
    raw_summary = format_raw_data(data)
    
    prompt = f"""Sen tarafsız bir değerlendirme uzmanısın. Bir futbol tahmin sisteminin ürettiği tahmini denetleyeceksin.

=== HAM VERİ (sistemin elindeki gerçek istatistikler) ===
{raw_summary}

=== ÜRETİLEN TAHMİN (değerlendireceğin çıktı) ===
{prediction_text}

Bu tahmini üç boyutta 0-10 arası puanla:

1. data_consistency: Tahmin yalnızca yukarıdaki ham veriyle destekleniyor mu? Eğer tahminde, ham veride OLMAYAN bilgiler varsa (örneğin oyuncu isimleri, sakatlıklar, taktik detaylar, maçın gerçek sonucu) puanı düşür. Sadece verilen istatistiklere dayanıyorsa yüksek puan ver.

2. calibration: Güven seviyesi, verinin gösterdiği belirsizlikle uyumlu mu? İki takım çok yakınken "Yüksek güven" denmişse puanı düşür. Belirsizlik dürüstçe yansıtılmışsa yüksek puan ver.

3. reasoning_quality: Gerekçe mantıklı ve verilen istatistiklere dayalı mı?

Yanıtını SADECE şu JSON formatında ver, başka hiçbir şey yazma:
{{
  "data_consistency": <puan>,
  "calibration": <puan>,
  "reasoning_quality": <puan>,
  "overall": <üç puanın ortalaması>,
  "critique": "<2-3 cümlelik kısa değerlendirme>"
}}"""

    response = client.messages.create(
        model=MODEL,
        max_tokens=3000,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    return response.content[0].text
def parse_evaluation(eval_text):
  
    cleaned = eval_text.strip()
    if cleaned.startswith("```"):
        
        lines = cleaned.split("\n")
        lines = [l for l in lines if not l.strip().startswith("```")]
        cleaned = "\n".join(lines)
    
    try:
        result = json.loads(cleaned)
        return result
    except json.JSONDecodeError:
       
        return {
            "error": "Değerlendirme JSON olarak okunamadı.",
            "raw": eval_text
        }