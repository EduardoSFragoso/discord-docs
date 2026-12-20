# Pedras Visuais — IDs de Card e Pedra Física

Mapeamento entre as pedras visuais (Evento de Evolução / Booster Costume
Enchant) e os itens correspondentes no db do rAthena.

- **Card** = item do encantamento (Type: Card, SubType: Enchant) gravado no
  slot do equipamento.
- **Pedra física** = o material (Type: Etc) consumido pelo encantamento.
- Custos de moeda conforme o LATAM (verificados in-game). O estoque do
  rAthena difere em um ponto: o grupo 36 do `item_enchant.yml` cobra **80x**
  Moeda de Apoio no slot 3 (LATAM: **180x**) — ajustar os `Amount` se esse
  encantamento for implementado no server.

## Pedras de Classe II (Topo)

| Pedra | Card | Pedra física |
|---|---|---|
| Atirador de Elite II (Topo) | 310000 (`Ranger_Top2`) | 1000008 |
| Mestre-Ferreiro II (Topo) | 310004 (`Mechanic_Top2`) | 1000012 |
| Sumo Sacerdote II (Topo) | 310008 (`Highpriest_Top2`) | 1000016 |
| Arquimago II (Topo) | 310181 (`Warlock_Top2`) | 1000214 |
| Paladino II (Topo) | 310187 (`Paladin_Top2`) | 1000218 |
| Algoz II (Topo) | 310191 (`Assassincross_Top2`) | 1000222 |
| Lorde II (Topo) | 310258 (`Runeknight_Top2`) | 1000297 |
| Criador II (Topo) | 310262 (`Genetic_Top2`) | 1000301 |
| Artistas II (Topo) | 310266 (`WanderMins_Top2`) | 1000305 |

## Pedras de Classe II (Meio)

| Pedra | Card | Pedra física |
|---|---|---|
| Atirador de Elite II (Meio) | 310001 (`Ranger_Middle2`) | 1000009 |
| Mestre-Ferreiro II (Meio) | 310005 (`Mechanic_Middle2`) | 1000013 |
| Sumo Sacerdote II (Meio) | 310009 (`Highpriest_Middle2`) | 1000017 |
| Arquimago II (Meio) | 310182 (`Warlock_Middle2`) | 1000215 |
| Paladino II (Meio) | 310186 (`Paladin_Middle2`) | 1000219 |
| Algoz II (Meio) | 310190 (`Assassincross_Middle2`) | 1000223 |
| Lorde II (Meio) | 310259 (`Runeknight_Middle2`) | 1000298 |
| Criador II (Meio) | 310263 (`Genetic_Middle2`) | 1000302 |
| Artistas II (Meio) | 310267 (`WanderMins_Middle2`) | 1000306 |

## Pedras de Classe II (Baixo)

| Pedra | Card | Pedra física |
|---|---|---|
| Atirador de Elite II (Baixo) | 310002 (`Ranger_Bottom2`) | 1000010 |
| Mestre-Ferreiro II (Baixo) | 310006 (`Mechanic_Bottom2`) | 1000014 |
| Sumo Sacerdote II (Baixo) | 310010 (`Highpriest_Bottom2`) | 1000018 |
| Arquimago II (Baixo) | 310183 (`Warlock_Bottom2`) | 1000216 |
| Paladino II (Baixo) | 310185 (`Paladin_Bottom2`) | 1000220 |
| Algoz II (Baixo) | 310189 (`Assassincross_Bottom2`) | 1000224 |
| Lorde II (Baixo) | 310260 (`Runeknight_Bottom2`) | 1000299 |
| Criador II (Baixo) | 310264 (`Genetic_Bottom2`) | 1000303 |
| Artistas II (Baixo) | 310268 (`WanderMins_Bottom2`) | 1000307 |

## Pedras de Classe II (Capa)

A tabela de Capa usa outra rodada de jobs (no lugar de Paladino/Algoz/Lorde,
são Guardião Real/Sicário/Bioquímico — jobs diferentes, não tradução variável
dos mesmos).

| Pedra | Card | Pedra física |
|---|---|---|
| Sentinela II (Capa) | 310003 (`Ranger_Robe2`) | 1000011 |
| Mecânico II (Capa) | 310007 (`Mechanic_Robe2`) | 1000015 |
| Arcobispo II (Capa) | 310011 (`Archbishop_Robe2`) | 1000019 |
| Arcano II (Capa) | 310180 (`Warlock_Robe2`) | 1000213 |
| Guardião Real II (Capa) | 310184 (`Royalguard_Robe2`) | 1000217 |
| Sicário II (Capa) | 310188 (`Guillotinecross_Robe2`) | 1000221 |
| Cavaleiro Rúnico II (Capa) | 310257 (`Runeknight_Robe2`) | 1000296 |
| Bioquímico II (Capa) | 310261 (`Genetic_Robe2`) | 1000300 |
| Músicos II (Capa) | 310265 (`WanderMins_Robe2`) | 1000304 |

## Genéricas

| Pedra | Card | Pedra física |
|---|---|---|
| Variável -3% (Topo) | 29156 (`Casting_Top`) | 25172 |
| Variável -3% (Meio) | 29157 (`Casting_Middle`) | 25173 |
| Variável -3% (Baixo) | 29158 (`Casting_Bottom`) | 25174 |
| Propriedade (Topo) | 310664 (`Magic_Top`) | 1000528 |
| Propriedade (Meio) | 310665 (`Magic_Middle`) | 1000529 |
| Propriedade (Baixo) | 310666 (`Magic_Bottom`) | 1000530 |
| Corpo a Corpo (Topo) | 310327 (`Melee_Top`) | 1000377 |
| Corpo a Corpo (Meio) | 310328 (`Melee_Middle`) | 1000378 |
| Corpo a Corpo (Baixo) | 310329 (`Melee_Bottom`) | 1000379 |
| Alcance (Topo) | 310325 (`Range_Top`) | 1000375 |
| Alcance (Meio) | 310330 (`Range_Middle`) | 25061 (`Range_Stone`, nomenclatura antiga) |
| Alcance (Baixo) | 310326 (`Range_Bottom`) | 1000376 |

## Premium — Pedras Dual

| Pedra | Card | Pedra física |
|---|---|---|
| Vel.Atq +1 (Dual) | 310654 (`ASPD_Robe_D`) | 1000520 |
| Conj. fixa -0,1 (Dual) | 310658 (`MinorCast_Robe_D`) | 1000521 |
| Conj. variável -5% (Dual) | 310659 (`Cast_Robe_D`) | 1000522 |
| Alcance (Dual) | 310660 (`Range_Robe_D`) | 1000523 |
| Corpo a Corpo (Dual) | 310661 (`Melee_Robe_D`) | 1000524 |
| Absorção de SP (Dual) | 310663 (`SPdrain_Robe_D`) | 1000525 |
| Absorção de HP (Dual) | 310662 (`HPdrain_Robe_D`) | 1000526 |
| Propriedade (Dual) | 310667 (`Magic_Robe_D`) | 1000527 |

## Armas de Apoio

Alvo: as armas de apoio da Lenore do Sino (`*_B_*`), grupo 36 do
`item_enchant.yml`. Material: **Moeda de Apoio (1000254)**.

### Slot 2 — 180x Moeda de Apoio

| Pedra | Card |
|---|---|
| Guerreiro 5 | 311388 (`Expert_Fighter5`) |
| Mira Apurada 5 | 4836 (`Expert_Archer5`) |
| Pedra do Mágico 5 | 311393 (`Expert_Magician5`) |

### Slot 3 — 180x Moeda de Apoio (LATAM; estoque rAthena: 80x)

| Pedra | Card |
|---|---|
| Crítico 5 (CRI +15) | 4844 (`Sharp5`) |
| Precisão 5 | 311399 (`Hit_Plus5`) |
| Anti-Atraso 5 | 311394 (`Attack_Delay_5`) |
| Variação 5 | 311404 (`Caster5`) |
