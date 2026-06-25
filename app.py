import gradio as gr
from data_agent import collect_match_data
from analysis_agent import analyze_matchup
from prediction_agent import predict_match
from evaluator_agent import evaluate_prediction, parse_evaluation

WORLD_CUP_CONTEXT = (
    "Bu maçlar nötr sahada oynanan bir turnuvaya (2022 Dünya Kupası, Katar) aittir. "
    "'Ev sahibi/deplasman' etiketleri yalnızca fikstür sıralamasını gösterir, "
    "gerçek bir saha avantajı yoktur. Saha avantajına dayalı yorum yapma; "
    "bunun yerine genel form ve momentuma odaklan."
)


def run_analysis(team_a, team_b):
    
    if not team_a or not team_b:
        return "⚠️ Lütfen iki takım adı da girin.", ""

    
    data = collect_match_data(team_a.strip(), team_b.strip())

    if "error" in data:
        return f"⚠️ {data['error']}", ""

  
    analysis = analyze_matchup(data, WORLD_CUP_CONTEXT)

  
    prediction = predict_match(analysis, team_a.strip(), team_b.strip())

    eval_raw = evaluate_prediction(data, prediction)
    eval_result = parse_evaluation(eval_raw)

    if "error" in eval_result:
        eval_text = "Değerlendirme okunamadı."
    else:
        eval_text = (
            f"**Veri Tutarlılığı:** {eval_result['data_consistency']}/10\n\n"
            f"**Kalibrasyon:** {eval_result['calibration']}/10\n\n"
            f"**Gerekçe Kalitesi:** {eval_result['reasoning_quality']}/10\n\n"
            f"**GENEL PUAN:** {eval_result['overall']}/10\n\n"
            f"---\n\n"
            f"**Değerlendirme Notu:**\n\n{eval_result['critique']}"
        )

    return prediction, eval_text


with gr.Blocks(title="Futbol Maç Analisti") as demo:
    gr.Markdown(
        """
        # ⚽ Agentic Futbol Maç Analisti
        """
    )

    with gr.Row():
        team_a_input = gr.Textbox(
            label="1. Takım",
            placeholder="Örn: Argentina",
            scale=1
        )
        team_b_input = gr.Textbox(
            label="2. Takım",
            placeholder="Örn: France",
            scale=1
        )

    analyze_btn = gr.Button("🔍 Analiz Et", variant="primary", size="lg")

    gr.Examples(
        examples=[
            ["Argentina", "France"],
            ["Brazil", "Croatia"],
            ["Morocco", "Portugal"],
            ["England", "France"],
        ],
        inputs=[team_a_input, team_b_input],
    )

    with gr.Row():
        with gr.Column(scale=2):
            gr.Markdown("### 📊 Maç Tahmini")
            prediction_output = gr.Markdown()
        with gr.Column(scale=1):
            gr.Markdown("### ✅ Değerlendirme")
            evaluation_output = gr.Markdown()

    analyze_btn.click(
        fn=run_analysis,
        inputs=[team_a_input, team_b_input],
        outputs=[prediction_output, evaluation_output]
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860)