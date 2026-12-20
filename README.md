# discord-docs

Repo para configs/docs do bot Discord (YAGPDB) e assets de mídia usados em comandos.

## 1. Docs do bot (YAGPDB)

| Doc | Conteúdo |
|---|---|
| [yagpdb-leveling-setup.md](yagpdb-leveling-setup.md) | Comandos 1–7: sistema de níveis (XP, recompensas de cargo, leaderboard) com templates completos |
| [yagpdb-commands-8-14.md](yagpdb-commands-8-14.md) | Comandos 8–14: menu de reação (`-rolemenu`) e loja de mídia (`-gif`/`-image`) com templates |
| [yagpdb-roles-and-media-guide.md](yagpdb-roles-and-media-guide.md) | Guia operacional do dia a dia: ordem de cargos, escada de recompensas, publicar menu, regras de link para GIF |

Fluxo recomendado: colar os templates dos dois primeiros no dashboard do
YAGPDB e usar o terceiro como manual de operação.


## Mídia para comandos

- `media/` contém **112 assets** usados nos comandos do Discord: emoticons GIF lossless e memes com sprites do jogo.
- Os assets foram gerados a partir de GRF Ragnarok, mas **permanecem neste repo por serem usados no Discord**.

## Organização

- Tools, docs, proxy e demais artefatos Ragnarok foram separados para `rathena-testserver/arquivos_sakray/discord-docs-ragnarok/`.
- Os artefatos ignorados ficam em `rathena-testserver/arquivos_sakray/discord-docs-ragnarok-ignored/` para revisão.
