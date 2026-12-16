# Mensagens (msgstringtable) e strings quentes — passada 3 RE

msgstringtable do client (`G:` `data\msgstringtable.txt`, 4023 entradas) cruzado com os enums MSI_* do rAthena (clif.hpp). 'funcoes' = funcoes do catalogo que usam o id como imediato (push/mov).

## Mensagens de interesse (MSI rAthena + familia enchant + busy)

| id | nome MSI (rAthena) | mensagem | funcoes |
|---|---|---|---|
(52 ids com refs no codigo

| 52 | `MSI_CANT_GET_ITEM_BECAUSE_WEIGHT` | You cannot carry more items because you are overweight. | `004779B0`, `0047FCC1`, `00489F61`, `0048ABC1`, `0048B821`, `0048C481` |
| 220 | `MSI_CANT_GET_ITEM_BECAUSE_COUNT` | You can't have this item because you will exceed the weight limit. | `00401300`, `00590370`, `005A4880`, `005A9410`, `005C0DB0`, `005C2670` |
| 372 | `MSI_CAN_NOT_EQUIP_ITEM` | You can't put this item on. | `0055D850`, `0077B380`, `007C4E20`, `00866B10`, `0086E730`, `008DB340` |
| 469 | `` | Weapon is temporarily enchanted with Poison element. | `00885F60`, `0092F4F0`, `00AA0090`, `00C864C0`, `00CE9A60`, `00D039D5` |
| 470 | `` | Weapon is temporarily enchanted with Holy element. | `00885F60`, `009B02F0`, `009B0380`, `009B17DD`, `009B5880`, `009B70D0` |
| 472 | `` | Armor is temporarily enchanted with the Holy element. | `00541E30`, `00590340`, `00590D50`, `008B4200`, `00924840`, `009B4360` |
| 663 | `MSI_CANT_USE_WHEN_SITDOWN` | You cannot use this item while sitting. | `0092F4F0`, `00AA0090`, `00C86740` |
| 1221 | `MSI_CANNOT_PARTYCALL` | The party member was not summoned because you are not the party leader. | `00453600`, `00AC2120`, `00C51652`, `00D442F0` |
| 1222 | `MSI_NO_PARTYMEM_ON_THISMAP` | There is no party member to summon in the current map. | `00453400`, `006F3390`, `00AC2120`, `00C51652`, `00D442F0` |
| 1266 | `MSI_MER_FINISH` | The mercenary contract has expired. | `007491D0`, `00AC2120`, `00D0D3A0` |
| 1267 | `MSI_MER_DIE` | The mercenary has died. | `00AC2120`, `00D0D3A0` |
| 1334 | `MSI_IMPOSSIBLE_SKILL_AREA` | This skill cannot be used within this area. | `00CA1803`, `00CE48B0` |
| 1335 | `MSI_IMPOSSIBLE_USEITEM_AREA` | This item cannot be used within this area. | `00CA1803`, `00CE48B0` |
| 1357 | `MSI_OPEN_EQUIPEDITEM_REFUSED` | This character's equipment information is not open to the public. | `00AC2120`, `00D0D3A0` |
| 1435 | `MSI_USESKILL_FAIL_MADOGEAR` | Item can only be used when Mado Gear is mounted. | `00AC2120`, `00CB3F10`, `00D0D3A0` |
| 1519 | `MSI_USESKILL_FAIL_CART` | Only available when cart is put on. | `00AC2120`, `00CB3F10`, `00D8F2A0` |
| 1563 | `MSI_RUNESTONE_MAKEERROR_OVERCOUNT` | Cannot create rune stone more than the maximum amount. | `00AC2120`, `00CEEFF0` |
| 1570 | `MSI_SKILL_RECIPE_NOTEXIST` | Inconvertible combination | `00AC2120`, `00C600F0` |
| 1572 | `MSI_SKILL_INVENTORY_KINDCNT_OVER` | Please secure some room in the inventory | `00A31A30`, `00AC2120`, `00CD0766`, `00D07800` |
| 1574 | `MSI_SKILL_SUCCESS` | Successful | `00AC2120`, `00D8F2A0` |
| 1575 | `MSI_SKILL_FAIL` | failed | `00CFB150`, `00D8F2A0` |
| 1581 | `MSI_SKILL_FAIL_MATERIAL_IDENTITY` | Items cannot be used in materials cannot be emotional. | `00AC2120`, `00CEEFF0`, `00DE901C`, `00DEAD30` |
| 1691 | `MSI_FAIL_NEED_EQUIPPED_BOW` | [Bow] must be equipped. | `00AC2120`, `00CB3F10`, `00D0D3A0` |
| 1863 | `MSI_ITEM_REUSE_LIMIT_SECOND` | Must be equipped with [Spear]. | `00CB3F10` |
| 1923 | `MSI_BUSY` | Please finish your current action (NPC dialog, crafting, etc.) and try again. | `00C86740`, `00CFCE10` |
| 1924 | `MSI_BUSY` | Job experience gained from hunting monsters increases by %.2f times for %d minut | `00AC2120`, `00CE9A60`, `00D1797B` |
| 1931 | `MSI_FAIELD_RIDING_OVERLAPPED` | While boarding reins is not available for items. | `00AC2120`, `00D1797B` |
| 1932 | `MSI_FAIELD_RIDING_OVERLAPPED` | This skill requires 1%% experience. | `00CB3F10` |
| 2094 | `MSI_PARTY_MASTER_CHANGE_SAME_MAP` | It is only possible to change the party leader while on the same map. | `00AC2120`, `00D167B0` |
| 2095 | `MSI_PARTY_MASTER_CHANGE_SAME_MAP` | In the current region it is not possible to change the party. | `00AC2120` |
| 2183 | `MSI_NOT_EXIST_MERGE_ITEM` | Merge items available does not exist. | `0074DE60`, `00AD124C`, `00C9DF00` |
| 2184 | `MSI_NOT_EXIST_MERGE_ITEM` | Act | `00AD124C`, `00C9DF00` |
| 2493 | `MSI_WRONG_BULLET` | This bullet is not suitable for the weapon you are equipping. | `00AA0090` |
| 2494 | `MSI_WRONG_BULLET` | This item you want to sell is not registered. Please register the item first. | `00957F50`, `00AA0090`, `00C86740` |
| 2554 | `MSI_FAIL_NEED_EQUIPPED_GUN_GATLING` | [Gatling Gun] weapon class must be equipped. | `00AA0090`, `00CB3F10` |
| 2555 | `MSI_FAIL_NEED_EQUIPPED_GUN_SHOTGUN` | [Shotgun] weapon class must be equipped. | `00971560`, `00AA0090`, `00CB3F10` |
| 2556 | `MSI_FAIL_NEED_EQUIPPED_GUN_RIFLE` | [Rifle] weapon class must be equipped. | `00AA0090`, `00CB3F10` |
| 2557 | `MSI_FAIL_NEED_EQUIPPED_GUN_HANDGUN` | [Revolver] weapon class must be equipped. | `00AA0090`, `00C7FD00`, `00CB3F10` |
| 2558 | `MSI_FAIL_NEED_EQUIPPED_PROPERTY_SAINT_BULLET` | [Silver Bullet] must be equipped. | `00AA0090` |
| 2561 | `MSI_FAIL_NEED_EQUIPPED_GUN_GRANADE` | [Grenade Launcher] weapon class must be equipped. | `00AA0090`, `00CB3F10` |
| 2963 | `MSI_IMPOSSIBLE_CHANGE_GUILD_MASTER_IN_SIEGE_TIME` | Currently in WoE hours, unable to delegate Guild leader | `00AA5E8C` |
| 2964 | `MSI_IMPOSSIBLE_CHANGE_GUILD_MASTER_NOT_TIME` | You have to wait for one day before delegating a new Guild leader | `00AA5E8C` |
| 3015 | `MSI_SWAP_EQUIPITEM_UNREGISTER_FIRST` | This item has been set for Swap Equipment. | `00AA5E8C` |
| 3022 | `MSI_PICKUP_FAILED_ITEMCREATE` | Inventory limit is over 70%, or you have less than 10 free inventory space. | `00797670`, `007E7270`, `00AA5E8C`, `00CFD560` |
| 3646 | `` | A card is inserted or it's enchanted. | `005DF1D0`, `005E22E0` |
| 3767 | `` | Enchanting Shadow has been canceled. | `0073E8D0` |
| 3813 | `` | The Spell Enchanting effect has been canceled. | `00D039D5` |
| 3826 | `MSI_MERCHANTSHOP_TOTA_LOVER_ZENY_ERR` | The total amount of items to sell exceeds the amount of Zeny you can have. \nPle | `00957F50` |
| 3837 | `MSI_ENCHANT_FAILED_OVER_WEIGHT` | It weighs more than 70%. Decrease the Weight and try again. | `006515F0`, `00652A60`, `00652B50`, `00652C40`, `00652D30`, `00652E30` |
| 3843 | `` | RODEX cannot be used during enchantment. | `00814A70`, `009168F0` |
| 3845 | `` | Bank cannot be used while enchanted. | `00A39340` |
| 3871 | `` | Cards, Random Options and Enchantments are maintained. | `007B0600` |

## Strings do exe mais referenciadas (top 120)

| va | refs | texto |
|---|---|---|
| `00FD2D10` | 464 | list too long |
| `00FCFDF8` | 251 | vector too long |
| `00FDA1A0` | 249 | Message |
| `01031188` | 136 | btn_ok_b |
| `00FD7070` | 133 | unordered_map/set too long |
| `0103117C` | 112 | btn_ok_a |
| `01031174` | 88 | btn_ok |
| `00FD708C` | 82 | invalid hash bucket count |
| `01027DA8` | 80 | btn_cancel |
| `01027DB4` | 79 | btn_cancel_a |
| `01027DC4` | 79 | btn_cancel_b |
| `0102F3D4` | 49 | txtbox_btn_c |
| `0102F3C4` | 47 | txtbox_btn_b |
| `0100C420` | 46 | effect\ring_blue.tga |
| `01011040` | 46 | _a.bmp |
| `01011048` | 46 | _b.bmp |
| `0102F3B4` | 45 | txtbox_btn_a |
| `0100F1B4` | 40 | effect\alpha_down.tga |
| `00FE78D8` | 38 | 1th argument must be boolean |
| `00FDA8A8` | 37 | second return value is not string... |
| `00FE78F8` | 33 | 2th argument must be string |
| `01006B18` | 33 | C_AddRandomUpgradeEnchant |
| `01006B34` | 33 | C_AddPerfectUpgradeEnchant |
| `01006B50` | 33 | C_GetSlotCount |
| `01006B60` | 33 | LuaFiles514\Lua Files\Enchant\EnchantList_f.lub |
| `01006B90` | 33 | LuaFiles514\Lua Files\Enchant\EnchantList.lub |
| `01006BC0` | 33 | CheckFile |
| `01006BCC` | 33 | LoadAllData |
| `00FD8FC0` | 32 | unknwon |
| `00FE78C4` | 32 | CAdventureGuideMgr |
| `01006AFC` | 32 | C_SetRandomUpgradeRequire |
| `00FE7670` | 31 | InsertWeaponSubMenu |
| `00FE7684` | 31 | InsertWeaponContents |
| `00FE769C` | 31 | InsertWeaponObtainGuide |
| `00FE76B4` | 31 | InsertArmor |
| `00FE76C0` | 31 | InsertArmorSubMenu |
| `00FE76D4` | 31 | InsertArmorContents |
| `00FE76E8` | 31 | InsertArmorObtainGuide |
| `00FE7700` | 31 | luafiles514\Lua Files\AdventureGuide\AdventureGuide_F.lub |
| `00FE773C` | 31 | luafiles514\Lua Files\AdventureGuide\Guide_Intro.lub |
| `00FE7774` | 31 | luafiles514\Lua Files\AdventureGuide\Guide_Episode.lub |
| `00FE77AC` | 31 | luafiles514\Lua Files\AdventureGuide\Guide_Monster.lub |
| `00FE77E4` | 31 | luafiles514\Lua Files\AdventureGuide\Guide_Quest.lub |
| `00FE781C` | 31 | luafiles514\Lua Files\AdventureGuide\Guide_Dungeon.lub |
| `00FE7854` | 31 | luafiles514\Lua Files\AdventureGuide\Guide_Weapon.lub |
| `00FE788C` | 31 | luafiles514\Lua Files\AdventureGuide\Guide_Armor.lub |
| `01006AE8` | 31 | C_AddUpgradeEnchant |
| `01036014` | 31 | btn_close_b |
| `00FE1B10` | 30 | effect\EF_BeginSpell.wav |
| `00FE7660` | 30 | InsertWeapon |
| `01086068` | 30 | effect\ring_white.tga |
| `00FE764C` | 29 | InsertDungeonReward |
| `01006AD4` | 29 | C_AddPerfectEnchant |
| `0100CE6C` | 29 | effect\ring_yellow.tga |
| `01006AC4` | 28 | C_SetEnchant |
| `01036008` | 28 | btn_close_a |
| `00FE70B0` | 27 | argment 1st is must number |
| `00FE7634` | 27 | InsertDungeonContents |
| `01031124` | 27 | rd.bmp |
| `00FE761C` | 26 | InsertDungeonSubMenu |
| `01006AB4` | 26 | C_SetGradeBonus |
| `0100C774` | 26 | effect\white02.bmp |
| `01010910` | 26 | effect\cloud11.tga |
| `0103111C` | 26 | ld.bmp |
| `01035FFC` | 26 | btn_close |
| `01048120` | 26 | You can get punished if you abuse it. |
| `01006AA0` | 25 | C_SetSuccessRate |
| `00FE760C` | 24 | InsertDungeon |
| `00FE75F8` | 23 | InsertQuestReward |
| `01006A90` | 23 | C_SetRequire |
| `01006A80` | 22 | C_SetCaution |
| `01031114` | 22 | md.bmp |
| `00FD25B4` | 21 | invalid stoi argument |
| `00FD25CC` | 21 | stoi argument out of range |
| `00FE75E4` | 21 | InsertQuestContents |
| `0100DF28` | 21 | effect\AG_ALL_BLOOM.wav |
| `0100F920` | 21 | effect\SKY_EMPEROR\ske_star_cannon.wav |
| `01015CF8` | 21 | grenade_fragment_saint |
| `01015D10` | 21 | grenade_fragment_reset |
| `0108658C` | 21 | effect\ring_red.tga |
| `00FE75D0` | 20 | InsertQuestSubMenu |
| `01006A74` | 20 | C_SetReset |
| `01007870` | 20 | Can't find global table '{0}' |
| `01007890` | 20 | Check error in '{0}' table and restart game  |
| `0100CAAC` | 20 | effect\AG_CLIMAX.wav |
| `0100EB50` | 20 | effect\thunder_plazma_blast_a.bmp |
| `0108BDC8` | 20 | effect\ac_center2.tga |
| `00FD86D4` | 19 | argument not found |
| `01006A5C` | 19 | C_ApproveRandomOption |
| `0100EBEC` | 19 | effect\twirl_soft.bmp |
| `010125B4` | 19 | System\Rune\rune_info.lub |
| `010125F0` | 19 | System\Rune\rune_desc.lub |
| `0101260C` | 19 | System\Rune\collection_desc.lub |
| `0101262C` | 19 | System\Rune\runeset_info.lub |
| `0101264C` | 19 | System\Rune\runeset_desc.lub |
| `0101266C` | 19 | System\Rune\runesystem_f.lub |
| `0101268C` | 19 | System\Rune\runeset_reward.lub |
| `010126AC` | 19 | main_rune |
| `010126B8` | 19 | CRuneSystemMgr main_rune X |
| `010126D4` | 19 | main_runeset_reward |
| `010126E8` | 19 | CRuneSystemMgr main_runeset_reward X |
| `01012710` | 19 | CRuneSystemMgr |
| `01012720` | 19 | error found : |
| `010864F0` | 19 | effect\alpha_center.tga |
| `010ADB48` | 19 | missing IHDR |
| `00FE75C4` | 18 | InsertQuest |
| `0100CA80` | 18 | climax\climax_bottom\climax_bottom_5.str |
| `0100EC20` | 18 | effect\thunder_ball_c.bmp |
| `01016950` | 18 | four_charm_wind_bottom |
| `01016968` | 18 | four_charm_wind |
| `0103110C` | 18 | rm.bmp |
| `00FD4C78` | 17 | '%s' expected |
| `00FD5C84` | 17 | deque<T> too long |
| `00FE75B0` | 17 | InsertMonsterReward |
| `01006A4C` | 17 | C_SetCondition |
| `01009F04` | 17 | LuaFiles514\Lua Files\OptionInfo\GameSettings.lub |
| `0100BD98` | 17 | EFFECT\plazma_b.bmp |
| `01016940` | 17 | four_charm_fire |
| `00FD8FD0` | 16 | WorldName |
| `00FD9168` | 16 | AuthToken |
