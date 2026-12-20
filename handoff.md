# Handoff — discord-docs (Discord)

> Repo para configs/docs do bot Discord (YAGPDB) e assets de mídia usados em comandos.

## O que o projeto é

1. **Config/docs do bot Discord (YAGPDB)**: sistema de níveis, menu de reação e loja de mídia `-gif`/`-image`.
   Templates completos nos docs `yagpdb-*.md`.
2. **Mídia para comandos Discord**: `media/` contém emoticons GIF lossless e memes com sprites do jogo.
   Os assets vêm de GRF Ragnarok, mas são usados no Discord.

## Validações relacionadas ao Discord

- **Emoticons**: 98 GIFs lossless (paleta global exata, timing do campo `speed` do ACT).
  Regra `emote_XXX.gif` = `/e(XXX+1)` confirmada contra balões renderizados.
- **Render de mídia para o bot**: offsets de capa/asa e costura cabeça-corpo foram validados para o renderizador do bot.
  Os detalhes técnicos e as tools de geração ficam no handoff Ragnarok.

## Documentos

- [yagpdb-leveling-setup.md](yagpdb-leveling-setup.md)
- [yagpdb-commands-8-14.md](yagpdb-commands-8-14.md)
- [yagpdb-roles-and-media-guide.md](yagpdb-roles-and-media-guide.md)

## Organização

- O conteúdo Ragnarok está em `rathena-testserver/arquivos_sakray/discord-docs-ragnarok/`.
- Os artefatos ignorados estão em `rathena-testserver/arquivos_sakray/discord-docs-ragnarok-ignored/`.
