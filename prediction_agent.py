from dotenv import load_dotenv
import os
from anthropic import Anthropic

load_dotenv()
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

MODEL = "claude-sonnet-4-6"


def predict_match(analysis_text, team_a_name, team_b_name):
   
    
    prompt = f"""Sen bir futbol tahmin uzmanısın. Aşağıda iki takım hakkında hazırlanmış bir istatistiksel analiz var. Bu analize dayanarak bir maç tahmini yap.

{analysis_text}

Bu analize dayanarak şunları üret:

1. TAHMİN EDİLEN SONUÇ: {team_a_name} galibiyeti / Beraberlik / {team_b_name} galibiyeti
2. GÜVEN SEVİYESİ: Düşük / Orta / Yüksek (tahmininin ne kadar net olduğunu belirt)
3. OLASI SKOR ARALIĞI: Örneğin "1-0 veya 2-1" gibi makul bir skor tahmini
4. GEREKÇE: Tahminini ADIM ADIM gerekçelendir. Her iddianı hangi spesifik sayıya dayandırdığını açıkça belirt. Özellikle şunları açıkla:
   - Tahmin edilen sonucu hangi istatistik destekliyor?
   - Önerdiğin skoru neden seçtin? (gol ortalamalarıyla ilişkilendir)
   - Karşı argüman var mı? (diğer takımı öne çıkaran bir veri var mı?)
   Sayıya dayanmak ile açıklamak farklı şeylerdir: sayıya dayan AMA o sayıdan sonuca nasıl ulaştığını da anlat.

Önemli kurallar:
- Yalnızca yukarıdaki analizde bulunan bilgilere dayan
- İki takım çok yakınsa bunu dürüstçe belirt ve güven seviyesini "Düşük" yap
- Kesin konuşma; futbolda sürpriz her zaman mümkündür
- Yalnızca sana verilen sayısal istatistiklere dayan (gol ortalaması, galibiyet/beraberlik/mağlubiyet, form). Aşağıdaki türden, sana VERİLMEYEN bilgileri kullanma veya tahmin etme:
  * "knockout/eleme aşaması", "grup aşaması" gibi tur ayrımları (sana sadece maç sonuçları verildi, hangi turda olduğu verilmedi)
  * "rotasyon yaptı", "kadrosunu dinlendirdi" gibi kadro yorumları
  * oyuncu isimleri, sakatlıklar, taktikler
  * maçların gerçek sonuçlarına dair önceden bildiğin hiçbir şey
- Eğer bir çıkarım yapıyorsan, onu yalnızca sana verilen sayılara dayandır. "Şu istatistik şöyle olduğu için..." biçiminde konuş.

Tahminini net ve özlü ver."""

    response = client.messages.create(
        model=MODEL,
        max_tokens=3000,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    return response.content[0].text