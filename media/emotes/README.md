# Emoticons do kRO → GIF (lossless)

Fonte: `data\sprite\이팩트\emotion.spr` + `emotion.act` (kRO 2022,
extraídos do **data.grf do Latam** — o "Event Horizon" instalado na
máquina original; em outro ambiente, use o emotion.spr/.act de qualquer
data.grf/kRO — este conjunto de emotes é conteúdo oficial do cliente).

## Arquivos

- `emote_XXX.gif` — emoticon puro, pixel a pixel.
  **A regra: `emote_XXX.gif` = comando `/e(XXX+1)`** (action 0 → `/e1`,
  action 97 → `/e98`). Alinhamento confirmado contra os balões de
  texto renderizados (e16="Thanks", e18="Sorry", e27="Help",
  e46="congratulations").
- `legenda_emotes.png` — folha com os 98 emotes renderizados e o `/eN`
  de cada um. Prévia com um frame do meio de cada animação.
- `manifest.json` — metadados simples.

## Perda zero (sim, de verdade)

- Os .spr são **paletados de 8 bits** (paleta ≤ 256, só 140 cores
  distintas em todo o arquivo) e **toda a transparência é binária**
  (alpha 255 ou 0 — conferido pixel a pixel no SPR inteiro).
- GIF também é paletado: saída usa **paleta global única exata**, sem
  quantização, sem dithering, transparência = índice 0.
  Cada pixel do GIF é o pixel do sprite original.
- O timing vem do próprio `.act`: campo `speed` da versão ≥ 2.2,
  duração por frame = `150/speed` ms (convenção roBrowser).

## Regenerar

```
python tools/emotes_gift.py
```

(requere só Pillow + numpy; lê os .spr/.act de
`tools/data/emotes/` — pasta gitignored: re-extraia do seu
data.grf/kRO antes de rodar)
