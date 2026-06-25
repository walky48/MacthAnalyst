from dotenv import load_dotenv
import os
from anthropic import Anthropic

load_dotenv()
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

MODEL = "claude-sonnet-4-6"


def format_team_data(team):
    matches = team["matches"]
    n = len(matches)
    
    wins = sum(1 for m in matches if m["result"] == "W")
    draws = sum(1 for m in matches if m["result"] == "D")
    losses = sum(1 for m in matches if m["result"] == "L")
    
    total_scored = sum(m["scored"] for m in matches)
    total_conceded = sum(m["conceded"] for m in matches)
    
    avg_scored = total_scored / n if n > 0 else 0
    avg_conceded = total_conceded / n if n > 0 else 0
    
    clean_sheets = sum(1 for m in matches if m["conceded"] == 0)
    
    lines = [f"Takım: {team['name']}"]
    lines.append(f"Toplam maç: {n}")
    lines.append("")
    lines.append("KESİN HESAPLANMIŞ İSTATİSTİKLER (bu sayıları olduğu gibi kullan, yeniden hesaplama):")
    lines.append(f"  - Galibiyet/Beraberlik/Mağlubiyet: {wins}/{draws}/{losses}")
    lines.append(f"  - Toplam atılan gol: {total_scored}")
    lines.append(f"  - Toplam yenen gol: {total_conceded}")
    lines.append(f"  - Maç başına atılan gol (ortalama): {avg_scored:.2f}")
    lines.append(f"  - Maç başına yenen gol (ortalama): {avg_conceded:.2f}")
    lines.append(f"  - Gol yemediği maç sayısı: {clean_sheets}")
    lines.append("")
    lines.append("Maç listesi:")
    
    for m in matches:
        lines.append(
            f"  - {m['date']} | vs {m['opponent']} ({m['venue']}) "
            f"| Attı: {m['scored']}, Yedi: {m['conceded']} | Sonuç: {m['result']}"
        )
    
    return "\n".join(lines)
def analyze_matchup(data, context):
    team_a_text = format_team_data(data["team_a"])
    team_b_text = format_team_data(data["team_b"])
    
    prompt = f"""Sen deneyimli bir futbol analistisin. Aşağıda iki takımın maç verileri var. Bu verileri analiz et.

BAĞLAM: {context}

{team_a_text}

{team_b_text}

Her iki takım için şu analizleri yap:
1. Form: Son maçlardaki genel gidişat (galibiyet/beraberlik/mağlubiyet dağılımı)
2. Hücum gücü: Maç başına attığı ortalama gol
3. Savunma gücü: Maç başına yediği ortalama gol
4. Saha performansı: Yukarıdaki BAĞLAM bilgisini dikkate alarak değerlendir
5. Genel değerlendirme: Hangi takım daha formda görünüyor ve neden

Analizini net ve özlü yap, gereksiz tablo ve emoji kullanma. Sadece sana verilen maç sonuçlarına dayan. Kadro, sakatlık, taktik gibi sana verilmeyen bilgilere dayanarak yorum yapma, bu tür bilgileri tahmin etme."""

    response = client.messages.create(
        model=MODEL,
        max_tokens=3000,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    return response.content[0].text

