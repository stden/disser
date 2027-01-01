// Диаграмма «гантели»: SWE-Bench Pro V2 (Scale AI, 22.09.2026), полный набор и подмножество HARD.
// Данные: labs.scale.com/leaderboard/swe_bench_pro_public_v2 (дата обращения 03.10.2026).
#import "@preview/cetz:0.5.3": canvas, draw
#import "style.typ": fig-page, ink, muted, grid-ink, bar-main, bar-alt

#show: fig-page

#let rows = (
  ("Opus 5 (Claude Code)", 99.4, 98.0),
  ("Fable 5.1 (Claude Code)", 99.1, 92.2),
  ("GPT-6 Astra (Codex)", 96.9, 90.2),
  ("Kimi-K3 (mini-swe-agent)", 97.7, 88.2),
  ("Sonnet 5 (Claude Code)", 93.15, 88.2),
  ("GPT-5.6 Terra (Codex)", 92.37, 86.3),
  ("GLM-5.3 (mini-swe-agent)", 95.6, 84.3),
  ("GPT-5.6 Sol (Codex)", 95.5, 82.4),
  ("Gemini 3.8 Flash (mini-swe-agent)", 94.86, 58.8),
  ("Inkling (mini-swe-agent)", 89.88, 56.9),
)

// Шкала 50–100 % шириной w (см)
#let w = 8.5
#let fmt(v) = {
  let t = str(calc.round(v, digits: 1))
  (if t.contains(".") { t } else { t + ".0" }).replace(".", ",")
}

#context canvas(length: 1cm, {
  import draw: *
  let n = rows.len()
  let step = 0.52
  let top = n * step
  // Полная самая длинная подпись определяет левую колонку холста.
  let label-width = calc.max(..rows.map(r => measure(text(size: 9.5pt)[#r.at(0)]).width))
  let plot-start = label-width / 1cm + 0.3
  let x(v) = plot-start + (v - 50) / 50 * w
  for v in (50, 60, 70, 80, 90, 100) {
    line((x(v), -0.1), (x(v), top), stroke: 0.4pt + grid-ink)
    content((x(v), -0.35), text(size: 9pt, fill: muted)[#v~%])
  }
  for (i, r) in rows.enumerate() {
    let (name, full, hard) = r
    let y = top - (i + 0.5) * step
    content((0.15, y), anchor: "west", box(width: label-width, align(right, text(size: 9.5pt)[#name])))
    line((x(hard), y), (x(full), y), stroke: 1.6pt + bar-alt)
    circle((x(hard), y), radius: 0.11, fill: white, stroke: 1.4pt + bar-main)
    circle((x(full), y), radius: 0.11, fill: bar-main, stroke: none)
    content((x(hard) - 0.2, y), anchor: "east", text(size: 8.5pt, fill: muted)[#fmt(hard)])
  }
  // легенда
  let ly = top + 0.45
  circle((x(52), ly), radius: 0.11, fill: bar-main, stroke: none)
  content((x(52) + 0.25, ly), anchor: "west", text(size: 9pt)[полный набор (642 задачи)])
  circle((x(80), ly), radius: 0.11, fill: white, stroke: 1.4pt + bar-main)
  content((x(80) + 0.25, ly), anchor: "west", text(size: 9pt)[подмножество HARD])
})
