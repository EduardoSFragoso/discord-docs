// Corrige o deslocamento da capa riding POR DIRECAO, no proprio .act
// Uso: abra o .act ORIGINAL da capa no ActEditor -> Scripts > Script Runner ->
//      ajuste os valores abaixo -> cole TUDO e rode -> Save As -> me mande pra renderizar.
//
// IMPORTANTE:
// - rode sempre a partir do .act ORIGINAL (reabra o arquivo antes de rodar de novo),
//   porque os empurroes somam no que ja estiver no arquivo;
// - direcoes do act (%8): 0=frente, 1=SW, 2=lado W, 3=NW, 4=costas, 5=NE, 6=lado E, 7=SE;
// - as direcoes sao AUTORAIS: W e E tem sinais independentes (nao inverta um pelo outro);
// - DY positivo DESCE, negativo SOBE; DX no lado W NEGATIVO puxa a asa pro personagem,
//   no lado E POSITIVO (e o espelho do W).
//
// VALIDACAO FINAL: os valores definitivos já estão aplicados em
// variantes-act/act-editor-fix/elemetal_master_riding_여.act (ver tabela no
// acteditor-passo-a-passo.md). Este script serve só pra recalibrar a partir
// do act ORIGINAL, se um dia os offsets mudarem de novo.

int DY_FRENTE = 0;  int DX_FRENTE = 0;
int DY_LADO_W = 0;  int DX_LADO_W = 0;
int DY_LADO_E = 0;  int DX_LADO_E = 0;
int DY_COSTAS = 12; int DX_COSTAS = 0;

act.Commands.Backup(_ => {
    for (int a = 0; a < act.NumberOfActions; a++) {
        int d = a % 8;
        int dx = 0, dy = 0;
        if (d == 0)      { dx = DX_FRENTE; dy = DY_FRENTE; }
        else if (d == 4) { dx = DX_COSTAS; dy = DY_COSTAS; }
        else if (d == 1 || d == 2 || d == 3) { dx = DX_LADO_W; dy = DY_LADO_W; }
        else { dx = DX_LADO_E; dy = DY_LADO_E; }   // 5, 6, 7
        if (dx == 0 && dy == 0) continue;
        var action = act[a];
        for (int f = 0; f < action.NumberOfFrames; f++) {
            var frame = action[f];
            for (int l = 0; l < frame.NumberOfLayers; l++) {
                frame[l].OffsetX += dx;
                frame[l].OffsetY += dy;
            }
        }
    }
}, "Corrige asa por direcao");
act.InvalidateVisual();

// Referencias: https://github.com/Tokeiburu/ActEditor/tree/main/doc (ActStructure.html, ScriptRunner.html)
