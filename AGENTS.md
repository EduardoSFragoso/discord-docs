# Diretrizes do projeto

## ⚠️ REGRA ABSOLUTA — NUNCA ABRIR/LER ARQUIVOS GIF

**NUNCA use `read_file` (ou qualquer leitura/renderização de imagem) em arquivos `.gif`.**
Ler um GIF carrega todos os frames na janela de contexto e **explode a sessão inteira**. Isso já matou 2 sessões.

- Para conferir um render animado, verifique por **meios indiretos**: tamanho do arquivo em bytes, número de frames/duração via script (ex.: Pillow rodando em bash, imprimindo só metadados), hash/bytes comparados com um render aprovado.
- PNGs individuais podem ser lidos com `read_file` sem problema — a proibição é só de GIF (e de qualquer arquivo animado grande).
- Esta regra vale **sempre**, inclusive ao "conferir uma amostra antes de passar os links".
