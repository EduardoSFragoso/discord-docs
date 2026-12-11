# Hercules vs rAthena — comparativo para o server de teste

Comparativo feito em 2026-12-10, sobre:

- **rAthena**: repositório local (`<pasta-de-projetos>/rathena`), o que roda
  no server de teste com PACKETVER 20250716 e o client 2025-07-16.
- **Hercules**: clone completo (v2026.10+3, commit de 2026-12-07),
  shallow desativado, 22.021 commits.

## Resumo

| Sistema | rAthena | Hercules | Decisivo pra gente? |
|---|---|---|---|
| Client 2025 (PACKETVER 20250716) | ✅ roda (é o que está em produção no teste) | ❌ core para em 2022 | **Sim** |
| Laphine Upgrade (pedras de enchant) | ✅ `db/re/laphine_upgrade.yml` | ❌ não tem | **Sim** |
| Laphine Synthesis | ✅ `db/re/laphine_synthesis.yml` | ❌ não tem | Sim |
| Random options (kRO 2018+) | ✅ nativo, `db/re/item_randomopt_*.yml` | ❌ só o sistema antigo de item options | **Sim** |
| Fides/Pontifex (pedras oficiais) | ✅ itens com script `laphine_upgrade()` | ❌ nenhuma referência | Sim |
| Item Reform | ✅ `db/re/item_reform.yml` | ✅ `db/re/item_reform_info.conf` + `item_reform_list.conf` | Paridade |
| Enchant Grade | ✅ `db/re/enchantgrade.yml` | ✅ `src/map/grader.h` + `db/re/enchant_db.conf` | Paridade |
| Lapine DDUONG / Upgrade UI (cubos) | — (usa laphine) | ✅ `db/re/item_lapineupgrade.conf` | Não |

## Detalhes

### 1. Client 2025 / packets

- **rAthena**: headers condicionais por data em `src/map/packets.hpp`,
  referências até `20250402`; PACKETVER é uma data livre
  (`src/config/packets.hpp`) e o 20250716 funciona — o server de teste
  é a prova empírica.
- **Hercules**: `src/map/packets.h` / `packets_struct.h` param em
  `20221024`; o shuffle RE para em `20211117`. Não há suporte a clients
  2024/2025 no core — exigiria portar estruturas de packets manualmente
  (Hercules historicamente depende de projetos externos de extração).

### 2. Laphine (Upgrade e Synthesis)

- **rAthena**: databases completas em `db/re/laphine_upgrade.yml` e
  `db/re/laphine_synthesis.yml` (+ templates em `db/import-tmpl/`),
  classes `LaphineUpgradeDatabase` / `LaphineSynthesisDatabase` em
  `src/map/itemdb.hpp`. É a base das nossas 8 pedras custom
  (`db/import/laphine_upgrade.yml`).
- **Hercules**: zero referências a laphine no código/db. O que existe é
  o **Lapine DDUONG / Lapine Upgrade** (sistema antigo de cubos,
  `item_lapineupgrade.conf` + `item_lapineddukddak`), que é outra coisa.

### 3. Random options

- **rAthena**: sistema kRO 2018+ nativo. Databases
  `db/re/item_randomopt_db.yml` / `item_randomopt_group.yml`; constantes
  `RDMOPT_*` geradas em runtime do db (prefixo em `src/map/itemdb.cpp`).
  1.126 itens nascem com random options (ver
  `randopt_rathena.md`).
- **Hercules**: o `db/item_options.conf` + `option_drop_groups.conf` são
  o sistema **antigo** de item options (estrutura index/value/param,
  `IT_OPT_*`), não o sistema de random options do client moderno. Sem
  script commands `getrandomoption`/`setrandomoption` e sem constantes
  `RDMOPT_*`. Toda a mecânica das pedras de enchant depende disso.

### 4. Fides / Pontifex

- **rAthena**: presentes no `item_db_usable.yml` (ex.: `Pontifex_Courage`,
  `Pontifex_Wisdom`, `Pontifex_Tenacity`...), padrão `Type: DelayConsume`
  + `Script: laphine_upgrade();` — que copiamos para as pedras custom.
- **Hercules**: nenhuma ocorrência de Pontifex/Fides em db/src.

### 5. Item Reform — paridade

- **rAthena**: `db/re/item_reform.yml`.
- **Hercules**: `db/re/item_reform_info.conf` +
  `db/re/item_reform_list.conf`, com enum `item_reform_status` em
  `src/map/itemdb.h`.

### 6. Enchant Grade — paridade

- **rAthena**: `db/re/enchantgrade.yml` (+ grupo `enchantgrades` nos
  script constants).
- **Hercules**: implementação própria (`src/map/grader.h`, com
  `grade_material`, `grade_blessing`, announce etc.) e
  `db/re/enchant_db.conf`.

## Conclusão

O **rAthena é a base certa** para este projeto: as três dependências
estruturais do server de teste (client 2025-07-16, pedras de laphine e
random options) só existem nele. Hercules está em paridade (ou à frente
em detalhes de implementação) em Item Reform e Enchant Grade, mas isso
não compensa o buraco de 3 anos de packets e a ausência dos sistemas que
o projeto usa. Sem evidência de que Hercules venha mais completo para as
mecânicas recentes do kRO — o rAthena é a referência.
