# Quadro de efeitos do client — passada 5 RE

Gerado por `tools/exe_catalog_pass5.py`. Cada funcao do catalogo foi perfilada: APIs de efeito (IAT) + strings que referencia. Enderecos sao tops de funcao.

Resumo: 616 funcoes chamam pelo menos uma API de efeito. Por area: registro=63, arquivo=220, janela=221, dll=52, processo=16, shell=35, sistema=21, rede=48.


## 1. Registro do Windows

Chaves/valores como string (3), com funcoes que as referenciam:

| string | va | refs |
|---|---|---|
| `Software\Gravity Test\Ragnarok` | `0104D8A0` | `00A716D0` |
| `Software\Gravity\Ragnarok-Teste` | `010949DC` | `00D61500` |
| `Software\Gravity Soft\RenewSetup` | `0109D264` | - |

Funcoes que chamam Reg* (com strings que citam):

| funcao | apis | strings |
|---|---|---|
| `005617A0` | RegCreateKeyExA, RegSetValueExA | `GUIDDEVICE`; `GUIDDRIVER`; `DEVICENAME` |
| `00797670` | RegCloseKey, RegCreateKeyExA, RegOpenKeyExA, RegQueryValueExA, RegSetValueExA, ShellExecuteA | `list too long`; `Message`; `CASH_CATEGORY`; `NeoCash` |
| `0079AFC0` | RegCloseKey, RegOpenKeyExA, RegQueryValueExA | `CURSLOT` |
| `0079B0F0` | RegCloseKey, RegOpenKeyExA, RegQueryValueExA | `Message`; `%d / %d`; `CURSLOT` |
| `0079F5F0` | RegCloseKey, RegCreateKeyExA, RegSetValueExA | `CURSLOT` |
| `00873B20` | RegCloseKey, RegOpenKeyExA, RegQueryValueExA | - |
| `00873BB0` | RegCloseKey, RegOpenKeyExA, RegQueryValueExA | `CHECKSAVE`; `BITWISE`; `PASSWORD` |
| `008818E0` | RegCloseKey, RegCreateKeyExA, RegSetValueExA | - |
| `00887990` | RegCloseKey, RegCreateKeyExA, RegOpenKeyExA, RegQueryValueExA, RegSetValueExA | `Message` |
| `00889AB0` | RegCloseKey, RegCreateKeyExA, RegSetValueExA | `CHECKSAVE`; `BITWISE` |
| `008BC0C0` | RegCloseKey, RegOpenKeyExA, RegQueryValueExA | - |
| `008BCF90` | RegCloseKey, RegCreateKeyExA, RegSetValueExA | `%sbook\%s.txt`; `book\%s.txt` |
| `008CCD70` | RegCloseKey, RegCreateKeyExA, RegSetValueExA | `SHOWTIPSATSTARTUP` |
| `008CCFE0` | RegCloseKey, RegCreateKeyExA, RegSetValueExA | `SHOWTIPSATSTARTUP` |
| `008CE1F0` | RegCloseKey, RegCreateKeyExA, RegOpenKeyExA, RegQueryValueExA, RegSetValueExA | `Message`; `CASH_CATEGORY`; `\NeoCash` |
| `008D0E90` | RegCloseKey, RegCreateKeyExA, RegSetValueExA | - |
| `008D1300` | RegCloseKey, RegCreateKeyExA, RegSetValueExA | `SHOWTIPSATSTARTUP` |
| `008D1370` | RegCloseKey, RegCreateKeyExA, RegSetValueExA | `SHOWTIPSATSTARTUP` |
| `00A33AF0` | RegCloseKey, RegOpenKeyExA, RegQueryValueExA | `SITEM%d%d%d`; `nothing`; `S_SKILL_USE_LEVEL%d%d%d` |
| `00A33DD0` | RegCloseKey, RegOpenKeyExA, RegQueryValueExA | - |
| `00A34090` | RegCloseKey, RegOpenKeyExA, RegQueryValueExA | `m_minimapZoomWnd`; `M_ISDRAGALL`; `M_ISDRAWCOMPASS`; `M_MINIMAPARGB`; `M_CHATWNDSTATUS`; `M_CHATWNDHEIGHT` |
| `00A4D540` | RegCloseKey, RegCreateKeyExA, RegSetValueExA | `SITEM%d%d%d`; `S_SKILL_USE_LEVEL%d%d%d` |
| `00A4D760` | RegCloseKey, RegCreateKeyExA, RegSetValueExA | `m_minimapZoomWnd`; `M_ISDRAGALL`; `M_ISDRAWCOMPASS`; `M_MINIMAPARGB`; `M_CHATWNDSTATUS`; `M_CHATWNDHEIGHT` |
| `00A86CA0` | RegCloseKey, RegCreateKeyExA, RegOpenKeyExA, RegQueryValueExA, RegSetValueExA | `openning.bik`; `BINKMODE` |
| `00A86EF0` | RegCloseKey, RegOpenKeyExA, RegQueryValueExA | `BINKMODE` |
| `00A86F60` | RegCloseKey, RegCreateKeyExA, RegSetValueExA | `BINKMODE` |
| `00A8BD40` | RegCreateKeyExA | - |
| `00A8BD70` | RegOpenKeyExA | - |
| `00A8BD90` | RegQueryValueExA | - |
| `00A8BDD0` | RegQueryValueExA | - |
| `00A8BE00` | RegSetValueExA | - |
| `00B2B450` | RegCloseKey | - |
| `00B31A80` | RegCloseKey | `\Navigation`; `ViewIcon` |
| `00B31AD0` | RegCloseKey | `\Navigation`; `ViewIcon` |
| `00B31ADE` | RegCloseKey | `\Navigation`; `ViewIcon` |
| `00B31B9D` | RegCloseKey | - |
| `00B396D0` | RegCloseKey | `\Navigation`; `ViewIcon` |
| `00B39720` | RegCloseKey | `\Navigation`; `ViewIcon` |
| `00B3972E` | RegCloseKey | `\Navigation`; `ViewIcon` |
| `00B397E2` | RegCloseKey | - |

(+23 funcoes no JSON)

## 2. Arquivos (lidos/criados/alterados)


### GRF/patch (2 strings)

| string | va | refs |
|---|---|---|
| `event.grf` | `0104DB90` | `00A71F30` |
| `data.grf` | `0109DA04` | `00DB9060` |

### Configs (.ini/.cfg/.conf/.xml) (6 strings)

| string | va | refs |
|---|---|---|
| `MonsterTalkTable.xml` | `0109B1E8` | `00D8AF50`, `00D8B0B6`, `00D8B0E7` |
| `nconfig.ini` | `0104E810` | `00A89640` |
| `PetTalkTable.xml` | `0109B1BC` | `00D8AF50` |
| `MonsterSkillInfo.xml` | `0109B1D0` | `00D8AF50` |
| `clientinfo.xml` | `0171D110` | - |
| `.\DATA.INI` | `0171D89F` | - |

### Saves/Screenshots (8 strings)

| string | va | refs |
|---|---|---|
| `savedata\OngoingSimpleViewList` | `0100567C` | `00645950`, `00645998`, `006459A8`, `006459D9`, `00645A5B` |
| `savedata\RecommendedActiveList` | `0100569C` | `00645950`, `00645998`, `006459A8`, `006459D9`, `00645A5B` |
| `SaveData\OptionInfo` | `01094E40` | `00D646C0`, `00D648A2`, `00D648B0`, `00D648CE`, `00D648CF` |
| `SaveData\ChatWndInfo_U` | `01094B84` | `00D646C0`, `00D648A2`, `00D648B0`, `00D648CE`, `00D648CF` |
| `%s\ScreenShot` | `0101F0C0` | `007AB3C0`, `00A75900` |
| `SaveData\UserKeys` | `00FDFDA4` | `00D646C0` |
| `savedata\UIInfo.temp` | `010425A4` | - |
| `savedata\shortcutlist` | `0109C0F8` | - |

### Paths absolutos (21 strings)

| string | va | refs |
|---|---|---|
| `<caminhoabs>` | `00FDA428` | `005AEEF0`, `005AEF38`, `005AEF46`, `005AF114`, `005AF122` |
| `<caminhoabs>` | `00FE15B0` | `005E5370`, `005E5507`, `005E5515`, `005E5531`, `005E57F0` |
| `<caminhoabs>` | `00FD8F48` | `0059C070`, `0059C1DA`, `0059C1E8`, `0059C204`, `0059C760` |
| `<caminhoabs>` | `00FD90F0` | `0059F6D0`, `0059F860`, `0059F86E`, `0059F88A`, `0059FAF0` |
| `<caminhoabs>` | `00FDA4E0` | `005B0010`, `005B01A7`, `005B01B5`, `005B01D1`, `005B0430` |
| `<caminhoabs>` | `00FDA568` | `005B0D90`, `005B0F27`, `005B0F35`, `005B0F51`, `005B11B0` |
| `<caminhoabs>` | `00FDA600` | `005B19E0`, `005B1BF1`, `005B1BFF`, `005B1C1B`, `005B1ED0` |
| `<caminhoabs>` | `00FDA698` | `005B2CA0`, `005B2E62`, `005B2E7E`, `005B2EAE`, `005B3190` |
| `<caminhoabs>` | `00FDA728` | `005B4600`, `005B4797`, `005B47A5`, `005B47C1`, `005B4A20` |
| `<caminhoabs>` | `00FDB218` | `005C2D90`, `005C2F27`, `005C2F35`, `005C2F51`, `005C31B0` |
| `<caminhoabs>` | `00FDB3F0` | `005C5E00`, `005C5F97`, `005C5FA5`, `005C5FC1`, `005C6220` |
| `<caminhoabs>` | `00FDB5D0` | `005C77C0`, `005C7968`, `005C7976`, `005C7992`, `005C7BF0` |
| `<caminhoabs>` | `00FDB690` | `005C9210`, `005C93D0`, `005C93DE`, `005C93FA`, `005C9680` |
| `<caminhoabs>` | `00FE1508` | `005E46A0`, `005E4837`, `005E4845`, `005E4861`, `005E4AD0` |
| `<caminhoabs> Solut` | `010127D0` | `00733C00`, `00733D00`, `00733DF0`, `00733EE0` |
| `<caminhoabs>` | `00FE1A10` | `005ED7E0`, `005EDBD0`, `005EDF10` |
| `<caminhoabs> Solut` | `010128A0` | `00734CC0`, `00735520` |
| `<caminhoabs>` | `00FD6DC0` | `0055CB10` |
| `<caminhoabs>` | `0104CB4C` | `00A48FD0` |
| `<caminhoabs>` | `00FD6B68` | - |
| `<caminhoabs> V142 C` | `010D673C` | - |

### Funcoes de escrita/alteracao (WriteFile/DeleteFile/CopyFile/SetFileAttributes/MoveFile/CreateDirectory/RemoveDirectory/SetCurrentDirectory)

| funcao | apis de alteracao | strings |
|---|---|---|
| `00DE6A20` | CopyFileA, DeleteFileA, MoveFileExA, WriteFile | `%s.erl`; `%s%d.erl`; `Microsoft Base Cryptographic Provide` |
| `00DB60C0` | DeleteFileA, RemoveDirectoryA, SetFileAttributesA | - |
| `00DE19B0` | CopyFileA, DeleteFileA, MoveFileExA | - |
| `00DF5330` | CopyFileA, DeleteFileA, SetCurrentDirectoryA | - |
| `00D314B0` | CopyFileA, CreateDirectoryA | `.\AI\USER_AI`; `.\AI\USER_AI\AI.lua`; `.\AI\AI.lua`; `.\AI\USER_AI\AI_M.lua`; `.\AI\AI_M.lua` |
| `00DF4D90` | DeleteFileA, WriteFile | - |
| `00DF9C00` | DeleteFileA, WriteFile | - |
| `00573A60` | WriteFile | - |
| `005D4570` | WriteFile | - |
| `006FB1B0` | CreateDirectoryA | `%s\%s(%04d%02d%02d)`; `%s.txt`; `%s-%04d.txt`; `%s(%04d%02d%2d)`; `%s\%s*.*` |
| `006FB800` | CreateDirectoryA | `%s\%s(%04d%02d%02d)`; `%s.txt`; `%s-%04d.txt`; `%s(%d)`; `%-30s [%02d-%02d-%02d %02d:%02d:%02d` |
| `006FBB50` | CreateDirectoryA | `%s\%s(%04d%02d%02d)`; `%s.txt`; `%s-%04d.txt`; `%s(%d)`; `%-30s [%02d-%02d-%02d %02d:%02d:%02d` |
| `006FBE50` | CreateDirectoryA | `%s\%s(%04d%02d%02d)`; `%s.txt`; `%s-%04d.txt`; `%s(%d)`; `%-30s [%02d-%02d-%02d %02d:%02d:%02d` |
| `00C3B990` | DeleteFileA | `Data\Table\EntryQueue.xls` |
| `00D646C0` | CreateDirectoryA | `SaveData\UserKeys`; `Lua Files\DataInfo\ChangeDirectoryLi`; `Lua Files\MsgString_KR`; `Lua Files\Common`; `Lua Files\wndInfo` |
| `00DB9060` | CreateDirectoryA | `/stove_sandbox`; `/stove_live`; `Stove `; `ApplyNPGE`; `QmSakray` |
| `00DB9E57` | CreateDirectoryA | `invalid stoi argument`; `stoi argument out of range`; `login.rsw`; `Replay`; `Navigationdata` |
| `00DE1690` | WriteFile | - |
| `00DE7140` | CreateDirectoryW | `\x%02x` |
| `00DEAE30` | WriteFile | - |
| `00DEE8B0` | WriteFile | - |
| `00E07CB0` | WriteFile | - |

## 3. Janelas (classes criadas/procuradas)

| funcao | apis | strings |
|---|---|---|
| `00A53FA0` | CreateWindowExA, RegisterClassExA | `ROWebBrowser`; `failed : CreateWindow() ` |
| `00A54420` | CreateWindowExA, RegisterClassExA | `ROWebBrowser`; `failed : CreateWindow() ` |
| `00A547A0` | CreateWindowExA, RegisterClassExA | `ROWebBrowser`; `failed : CreateWindow() ` |
| `00A547D8` | CreateWindowExA, RegisterClassExA | `ROWebBrowser`; `failed : CreateWindow() ` |
| `00A54B60` | CreateWindowExA, RegisterClassExA | `ROWebBrowser`; `failed : CreateWindow() ` |
| `00DB6670` | FindWindowA, RegisterClassA | `Window_XPos`; `Window_YPos`; `Shell_TrayWnd`; `Window Creation Failed` |
| `005FC5C0` | DialogBoxParamA | `dbghelp.dll`; `StackWalk`; `GetTimestampForLoadedLibrary`; `EnumerateLoadedModules`; `Module Name: %s` |
| `00A54570` | CreateWindowExA | `ReBarWindow32`; `addressbar`; `COMBOBOX` |
| `00D6AD80` | FindWindowA | `Ragnarok Setup`; `BuyingStoreItemList.txt`; `mp3NameTable.txt`; `indoorRswTable.txt` |

## 4. DLLs carregadas por nome (LoadLibrary)

| dll (string) | va | refs |
|---|---|---|
| `ws2_32.dll` | `0108F2DC` | `00C13EF0`, `00C14B10`, `00C14BD5` |
| `kernel32.dll` | `011D8140` | `00DE6400`, `00DE6460`, `00E003D0` |
| `kernel32.dll` | `0104E800` | `00A89CD0`, `00DB6E40` |
| `psapi.dll` | `0104E924` | `00A89CD0`, `00DB7200` |
| `ntdll.dll` | `011DB9A0` | `00E003D0`, `00E02580` |
| `.\?.dll;!\?.dll;!\loadall.dll` | `00FD4744` | `00528EF0` |
| `libcurl.dll` | `00FDB474` | `005C6E50` |
| `dbghelp.dll` | `00FE5FA0` | `005FC5C0` |
| `t2embed.dll` | `0104DF58` | `00A7BD70` |
| `advapi32.dll` | `0104E8A4` | `00A896E0` |
| `IMESCHLP.dll` | `0104ED58` | `00A99160` |
| `GDI32.dll` | `010889B0` | `00B40460` |
| `api-ms-win-core-synch-l1-2-0.dll` | `010A5070` | `00DBBCB4` |
| `kernel32.dll` | `010A50B4` | `00DBBCB4` |
| `aclayers.dll` | `011DC688` | `00E003D0` |
| `0123456789ABCDEF0123456789abcdefSCSKAppLink.dll` | `0104EBE0` | - |
| `advapi32.dll` | `017171CC` | - |
| `BaseSDK.dll` | `017173B8` | - |
| `ddraw.dll` | `017177CE` | - |
| `gdi32.dll` | `01717806` | - |
| `IAPSDK.dll` | `01717986` | - |
| `imm32.dll` | `017181D7` | - |
| `IPHLPAPI.DLL` | `017182A6` | - |
| `kernel32.dll` | `017182D8` | - |
| `msvcp140.dll` | `01718D19` | - |
| `netapi32.dll` | `0171A384` | - |
| `oleaut32.dll` | `0171A39B` | - |
| `psapi.dll` | `0171A3EB` | - |
| `shell32.dll` | `0171A40C` | - |
| `shlwapi.dll` | `0171A43B` | - |
| `user32.dll` | `0171A467` | - |
| `vcruntime140.dll` | `0171A899` | - |
| `wininet.dll` | `0171AA5D` | - |
| `winmm.dll` | `0171AA7F` | - |
| `ws2_32.dll` | `0171AAE9` | - |
| `ucrtbase.dll` | `0171ABBF` | - |
| `bcrypt.dll` | `0171B6F5` | - |
| `binkw32.dll` | `0171B7B5` | - |
| `d3d9.dll` | `0171B8B0` | - |
| `D3DX9_43.dll` | `0171B8CD` | - |
| `GdiPlus.dll` | `0171B95D` | - |
| `granny2.dll` | `0171BA54` | - |
| `ijl15.dll` | `0171BF8A` | - |
| `Mss32.dll` | `0171BFBD` | - |
| `combase.dll` | `0171C48E` | - |
| `ole32.dll` | `0171C4AB` | - |
| `combase.dll` | `0171C4C4` | - |
| `ole32.dll` | `0171C4E3` | - |

Funcoes que chamam LoadLibrary/GetProcAddress, com strings:

- `00528B70`: `LOADLIB: `; `_LOADLIB`
- `005C6E50`: `libcurl.dll`; `curl_global_init`; `curl_global_cleanup`; `curl_slist_append`; `curl_formadd`; `curl_easy_init`
- `005FC5C0`: `dbghelp.dll`; `StackWalk`; `GetTimestampForLoadedLibrary`; `EnumerateLoadedModules`; `Module Name: %s`; `Time Stamp: 0x%08x - %s`
- `00A54570`: `ReBarWindow32`; `addressbar`; `COMBOBOX`
- `00A7BC80`: `TTDeleteEmbeddedFont`
- `00A7BCC0`: `TTDeleteEmbeddedFont`
- `00A7BCF0`: `TTDeleteEmbeddedFont`
- `00A7BD70`: `t2embed.dll`
- `00A7BFB0`: `TTLoadEmbeddedFont`
- `00A7C070`: `http://`; `TTLoadEmbeddedFont`; `http://<ip>`; `http://`; `http://www.`
- `00A7C1C1`: `TTLoadEmbeddedFont`
- `00A7C1CF`: `TTLoadEmbeddedFont`
- `00A7C412`: `TTLoadEmbeddedFont`
- `00A89B90`: -
- `00A89CD0`: `kernel32.dll`; `CreateToolhelp32Snapshot`; `Module32First`; `Module32Next`; `Process32First`; `Process32Next`
- `00A98C50`: `LoadSCSK`; `StartSCSK`; `StopSCSK`; `GetRealAscii`
- `00A98E10`: `LoadSCSK`; `StartSCSK`; `StopSCSK`; `GetRealAscii`
- `00A98FF0`: `QueryIMEHelper`; `IMESCHLP`; `5,01,2600,1832`; `Secure Game Pack`
- `00A99160`: `Message`; `QueryIMEHelper`; `IMESCHLP`; `:::Warning:::`; `IMESCHLP.dll`; `5,01,2600,1832`
- `00A99320`: `QueryIMEHelper`; `IMESCHLP`; `5,01,2600,1832`
- `00A99360`: `Message`; `QueryIMEHelper`; `IMESCHLP`; `5,01,2600,1832`
- `00B40460`: `Message`; `GDI32.dll`; `TextOutW`
- `00C13EF0`: `select`; `ws2_32.dll`; `connect`; `closesocket`
- `00C14B10`: `select`; `Failed to load Winsock library!`; `ws2_32.dll`; `Module Hooking Error`; `GetProcAddress("send") Failed.`; `GetProcAddress("recv") Failed.`
- `00C14BD5`: `select`; `ws2_32.dll`; `Module Hooking Error`; `GetProcAddress("recv") Failed.`; `connect`; `closesocket`

## 5. Rede

URLs como string (17):

| url | va | refs |
|---|---|---|
| `http://` | `01093588` | `00D22550`, `00D22591`, `00D2259F`, `00D225B4`, `00D229BE` |
| `http://` | `01093528` | `00D22550`, `00D22591`, `00D2259F`, `00D225B4` |
| `http://` | `01093540` | `00D22550`, `00D22591`, `00D2259F`, `00D225B4` |
| `https://` | `010935D0` | `00D22550`, `00D22591`, `00D2259F`, `00D225B4` |
| `https://member.` | `01093650` | `00D22550`, `00D22591`, `00D2259F`, `00D225B4` |
| `http://` | `010937A8` | `00D2B400`, `00D2B43E`, `00D2B44C`, `00D2B468` |
| `http://` | `0109DB10` | `00DB9E57`, `00DB9F04`, `00DB9FAA`, `00DBA042` |
| `http://` | `0109DB50` | `00DB9E57`, `00DB9F04`, `00DB9FAA`, `00DBA042` |
| `http://` | `0104DC34` | `00A716D0`, `00A7C070`, `00D57780` |
| `http://` | `0104DEB0` | `00A756A0`, `00A763C0`, `00DB8100` |
| `https://cs.` | `00FE6790` | `00603600` |
| `http://ro.hangame.com/login/loginstep.asp?prevURL=/NHNCommon` | `01031558` | `008848D0` |
| `http://<ip>` | `0104DF90` | `00A7C070` |
| `http://` | `0104DFA8` | `00A7C070` |
| `http://www.` | `0104DFC0` | `00A7C070` |
| `https://` | `01093428` | `00D29630` |
| `http://t.` | `01093468` | `00D29630` |

Funcoes que resolvem host (gethostbyname) ou conectam, com strings:

| funcao | apis | strings |
|---|---|---|
| `006FCF50` | gethostbyname, gethostname | - |
| `00C13FC0` | connect, gethostbyname, htons, inet_addr, inet_ntoa, ioctlsocket | `Failed to setup select mode` |
| `00D24C53` | RegCloseKey, RegCreateKeyExA, RegSetValueExA, gethostbyname, gethostname, inet_ntoa | `Message`; `CASH_CATEGORY`; `\NeoCash`; `%s.rsw`; `^FF7800` |
| `00D2509E` | RegCloseKey, RegCreateKeyExA, RegSetValueExA, gethostbyname, gethostname, inet_ntoa | `Message`; `CASH_CATEGORY`; `\NeoCash`; `%s.rsw`; `<ip>` |
| `00D29630` | ShellExecuteA, gethostbyname, gethostname, inet_ntoa | `Message`; `%s(%d)`; `https://`; `http://t.`; `%02x%02x%02x%02x%02x%02x` |
| `00D29FE0` | closesocket, gethostbyname, htons, sendto | - |
| `00D2B1F0` | closesocket, gethostbyname, htons, sendto | - |
| `00DEA840` | WSAStartup, closesocket, gethostbyname, htons, inet_addr, sendto | - |

## 6. Processo, mutex, shell e sistema


### Processo/mutex (16 funcoes)

| funcao | apis | strings |
|---|---|---|
| `00DB63D0` | CreateProcessA | `%s %s %s %c %s` |
| `00DB6A30` | CloseHandle, CreateProcessA | `/launcherRESTART:` |
| `00DB9060` | CreateDirectoryA, CreateMutexA, FindFirstFileA, GetCurrentDirectoryA, MessageBoxA | `/stove_sandbox`; `/stove_live`; `Stove `; `ApplyNPGE`; `QmSakray` |
| `00DB9E57` | CloseHandle, CreateDirectoryA, CreateProcessA, DestroyWindow, FindFirstFileA, ReleaseMutex, ShellExecuteA | `invalid stoi argument`; `stoi argument out of range`; `login.rsw`; `Replay`; `Navigationdata` |
| `00DB9F04` | CloseHandle, CreateProcessA, DestroyWindow, ShellExecuteA | `invalid stoi argument`; `stoi argument out of range`; `http://`; `http://` |
| `00DB9FAA` | CloseHandle, CreateProcessA, DestroyWindow, ShellExecuteA | `invalid stoi argument`; `stoi argument out of range`; `http://`; `http://` |
| `00DBA042` | CloseHandle, CreateProcessA, DestroyWindow, ShellExecuteA | `invalid stoi argument`; `stoi argument out of range`; `http://`; `http://` |
| `00DE1DC0` | CreateMutexA | - |
| `00DE21A0` | CloseHandle, CreateMutexA, ReleaseMutex | - |
| `00DE3110` | CloseHandle, CreateMutexA | - |
| `00DE44D0` | CloseHandle, CreateProcessA | - |
| `00DE6A20` | CloseHandle, CopyFileA, CreateFileA, CreateMutexA, DeleteFileA, GetModuleFileNameA, MoveFileExA, SetFilePointer, WriteFile | `%s.erl`; `%s%d.erl`; `Microsoft Base Cryptographic Provide` |
| `00DE7140` | CloseHandle, CreateDirectoryW, CreateFileA, CreateProcessA, FindFirstFileA, GetFileSize, GetModuleHandleA, GetProcAddress, OpenMutexA, ReadFile, SetFilePointer | `\x%02x` |
| `00DE901C` | OpenMutexA | `\x%02x` |
| `00DEA090` | CreateProcessA | - |
| `00DEB020` | CloseHandle, MapViewOfFile, OpenMutexA, ReleaseMutex, UnmapViewOfFile | - |

### Shell (35 funcoes)

| funcao | apis | strings |
|---|---|---|
| `006022D0` | ShellExecuteA | - |
| `0060236E` | ShellExecuteA | - |
| `0060237C` | ShellExecuteA | - |
| `00602408` | ShellExecuteA | - |
| `00603600` | ShellExecuteA | `Message`; `https://cs.` |
| `00796F80` | ShellExecuteA | - |
| `00797670` | RegCloseKey, RegCreateKeyExA, RegOpenKeyExA, RegQueryValueExA, RegSetValueExA, ShellExecuteA | `list too long`; `Message`; `CASH_CATEGORY`; `NeoCash` |
| `007A3A70` | ShellExecuteA | - |
| `007B1C20` | ShellExecuteA | `Message` |
| `007C0DF0` | ShellExecuteA | - |
| `00804320` | ShellExecuteA | - |
| `00814A70` | ShellExecuteA | `list too long`; `Message`; `REC End please` |
| `008620E0` | ShellExecuteA | - |
| `00881610` | ShellExecuteA | - |
| `008848D0` | ShellExecuteA | `Message`; `gravity`; `http://ro.hangame.com/login/loginste`; `unknown account class found!` |
| `00885800` | ShellExecuteA | `Message` |
| `00885A30` | ShellExecuteA | - |
| `00A756A0` | ShellExecuteA | `http://` |
| `00A763C0` | ShellExecuteA | `http://` |
| `00D22550` | ShellExecuteA | `Message`; `http://`; `http://`; `http://`; `https://` |
| `00D22591` | ShellExecuteA | `Message`; `http://`; `http://`; `http://`; `https://` |
| `00D2259F` | ShellExecuteA | `Message`; `http://`; `http://`; `http://`; `https://` |
| `00D225B4` | ShellExecuteA | `Message`; `http://`; `http://`; `http://`; `https://` |
| `00D229BE` | ShellExecuteA | `Message`; `http://` |
| `00D22C3C` | ShellExecuteA | `Message` |
| `00D29630` | ShellExecuteA, gethostbyname, gethostname, inet_ntoa | `Message`; `%s(%d)`; `https://`; `http://t.`; `%02x%02x%02x%02x%02x%02x` |
| `00D2B400` | ShellExecuteA | `Message`; `http://` |
| `00D2B43E` | ShellExecuteA | `Message`; `http://` |
| `00D2B44C` | ShellExecuteA | `Message`; `http://` |
| `00D2B468` | ShellExecuteA | `Message`; `http://` |
| `00DB8100` | ShellExecuteA, ShowWindow | `http://` |
| `00DB9E57` | CloseHandle, CreateDirectoryA, CreateProcessA, DestroyWindow, FindFirstFileA, ReleaseMutex, ShellExecuteA | `invalid stoi argument`; `stoi argument out of range`; `login.rsw`; `Replay`; `Navigationdata` |
| `00DB9F04` | CloseHandle, CreateProcessA, DestroyWindow, ShellExecuteA | `invalid stoi argument`; `stoi argument out of range`; `http://`; `http://` |
| `00DB9FAA` | CloseHandle, CreateProcessA, DestroyWindow, ShellExecuteA | `invalid stoi argument`; `stoi argument out of range`; `http://`; `http://` |
| `00DBA042` | CloseHandle, CreateProcessA, DestroyWindow, ShellExecuteA | `invalid stoi argument`; `stoi argument out of range`; `http://`; `http://` |

### Sistema (21 funcoes)

| funcao | apis | strings |
|---|---|---|
| `00529110` | GetModuleFileNameA | `unable to get ModuleFileName` |
| `005FC050` | GetModuleFileNameA | - |
| `005FC170` | GetModuleFileNameA | - |
| `005FC5C0` | DialogBoxParamA, GetModuleFileNameA, GetModuleHandleA, GetProcAddress, LoadLibraryA | `dbghelp.dll`; `StackWalk`; `GetTimestampForLoadedLibrary`; `EnumerateLoadedModules`; `Module Name: %s` |
| `00D1F310` | GetModuleFileNameA, fopen, fread | - |
| `00D1F8B0` | GetModuleFileNameA, fopen, fread | - |
| `00D61500` | GetModuleFileNameA, RegCreateKeyExA, RegSetValueExA | `Software\Gravity\Ragnarok-Teste`; `RagPath` |
| `00DE2AD0` | CloseHandle, CreateFileA, GetFileSize, GetSystemDirectoryA, LoadLibraryA, RegCloseKey, RegOpenKeyExA, RegQueryValueExA, RegSetValueExA | - |
| `00DE4C50` | GetModuleFileNameA | - |
| `00DE4CA0` | GetModuleFileNameW | - |
| `00DE6A20` | CloseHandle, CopyFileA, CreateFileA, CreateMutexA, DeleteFileA, GetModuleFileNameA, MoveFileExA, SetFilePointer, WriteFile | `%s.erl`; `%s%d.erl`; `Microsoft Base Cryptographic Provide` |
| `00DE9E20` | GetModuleFileNameW, RegCloseKey, RegDeleteValueA, RegOpenKeyExA, RegQueryValueExA | - |
| `00DF4B30` | CloseHandle, CreateFileA, CreateFileMappingA, GetFileSize, GetModuleFileNameA, MapViewOfFile, UnmapViewOfFile | - |
| `00DF5330` | CopyFileA, DeleteFileA, FindFirstFileA, FindNextFileA, GetCurrentDirectoryA, GetModuleFileNameA, SetCurrentDirectoryA | - |
| `00DF71D0` | GetWindowsDirectoryW | - |
| `00DF9990` | CloseHandle, CreateFileA, CreateFileMappingA, GetFileSize, GetModuleFileNameA, MapViewOfFile, UnmapViewOfFile | - |
| `00DFA490` | GetComputerNameA, GetUserNameA | - |
| `00DFBFD0` | GetComputerNameA, GetUserNameA | - |
| `00DFD6D0` | GetComputerNameA, GetUserNameA | - |
| `00DFFF30` | GetComputerNameA, GetUserNameA | - |
| `00E003D0` | GetCurrentDirectoryA, GetModuleHandleA, GetProcAddress, GetWindowsDirectoryA, RegCloseKey, RegOpenKeyExA, RegQueryValueExA | `GetVersionExA`; `kernel32.dll`; `RtlGetVersion`; `ntdll.dll`; `GetNativeSystemInfo` |

## 7. Recursos do jogo (tipos de arquivo referenciados)

.bmp=1898, .wav=441, .tga=345, .act=201, .spr=196, .txt=65, .lub=51, .lua=22, .rsm=20, .rsw=13, .pal=6, .jpg=5, .rsm2=4, .ebm=3, .png=3, .mp3=2, .gat=1

Top strings de recursos com mais refs:

| string | va | refs |
|---|---|---|
| `effect\EF_BeginSpell.wav` | `00FE1B10` | `005EFAD0`, `005EFAEB`, `005EFB23`, `006D4AA0`, `00750130` |
| `luafiles514\Lua Files\AdventureGuide\AdventureGuid` | `00FE7700` | `00622AF0`, `00622B4A`, `00622B58`, `00622B75`, `00622BEC` |
| `luafiles514\Lua Files\AdventureGuide\Guide_Intro.l` | `00FE773C` | `00622AF0`, `00622B4A`, `00622B58`, `00622B75`, `00622BEC` |
| `luafiles514\Lua Files\AdventureGuide\Guide_Episode` | `00FE7774` | `00622AF0`, `00622B4A`, `00622B58`, `00622B75`, `00622BEC` |
| `luafiles514\Lua Files\AdventureGuide\Guide_Monster` | `00FE77AC` | `00622AF0`, `00622B4A`, `00622B58`, `00622B75`, `00622BEC` |
| `luafiles514\Lua Files\AdventureGuide\Guide_Quest.l` | `00FE77E4` | `00622AF0`, `00622B4A`, `00622B58`, `00622B75`, `00622BEC` |
| `luafiles514\Lua Files\AdventureGuide\Guide_Dungeon` | `00FE781C` | `00622AF0`, `00622B4A`, `00622B58`, `00622B75`, `00622BEC` |
| `luafiles514\Lua Files\AdventureGuide\Guide_Weapon.` | `00FE7854` | `00622AF0`, `00622B4A`, `00622B58`, `00622B75`, `00622BEC` |
| `luafiles514\Lua Files\AdventureGuide\Guide_Armor.l` | `00FE788C` | `00622AF0`, `00622B4A`, `00622B58`, `00622B75`, `00622BEC` |
| `LuaFiles514\Lua Files\Enchant\EnchantList_f.lub` | `01006B60` | `00651B50`, `00651B90`, `00651BA0`, `00651BCE`, `00651C75` |
| `LuaFiles514\Lua Files\Enchant\EnchantList.lub` | `01006B90` | `00651B50`, `00651B90`, `00651BA0`, `00651BCE`, `00651C75` |
| `LuaFiles514\Lua Files\OptionInfo\GameSettings.lub` | `01009F04` | `0068E510`, `0068E563`, `0068E571`, `0068E585`, `0068E624` |
| `EFFECT\plazma_a.bmp` | `0100BD84` | `006C7B80`, `006C7BBD`, `006C7BD3`, `006C7C07`, `006C7C49` |
| `EFFECT\plazma_b.bmp` | `0100BD98` | `006C7B80`, `006C7BBD`, `006C7BD3`, `006C7C07`, `006C7C49` |
| `effect\ring_blue.tga` | `0100C420` | `006CF280`, `00ADEA50`, `00AE5DE0`, `00AFEA40`, `00AFFAC0` |
| `effect\white02.bmp` | `0100C774` | `006D0EC0`, `006D10D0`, `00B04D60`, `00BB80E0`, `00BB9B40` |
| `effect\AG_CLIMAX.wav` | `0100CAAC` | `006D2AD0`, `006D2B1F`, `006D2B32`, `006D2B6A`, `006D2BD3` |
| `effect\ring_yellow.tga` | `0100CE6C` | `006D6A70`, `00AE3CC0`, `00B16F20`, `00B17570`, `00BA5D90` |
| `effect\AG_ALL_BLOOM.wav` | `0100DF28` | `006DC8D0`, `006DC920`, `006DC939`, `006DC99D`, `006DC9E9` |
| `effect\thunder_plazma_blast_a.bmp` | `0100EB50` | `006E68D0`, `006E692B`, `006E693B`, `006E697A`, `006E69F0` |
| `effect\twirl_soft.bmp` | `0100EBEC` | `006E68D0`, `006E692B`, `006E693B`, `006E697A`, `006E69F0` |
| `effect\thunder_ball_c.bmp` | `0100EC20` | `006E68D0`, `006E692B`, `006E693B`, `006E697A`, `006E69F0` |
| `effect\alpha_down.tga` | `0100F1B4` | `006EBAA0`, `00ADC190`, `00ADC4D0`, `00ADF560`, `00AFFAC0` |
| `effect\SKY_EMPEROR\ske_star_cannon.wav` | `0100F920` | `006EFF20`, `006EFF7E`, `006EFF8E`, `006F004F`, `006F0140` |
| `effect\cloud11.tga` | `01010910` | `006F8550`, `006F85E7`, `00AE2A70`, `00B0A800`, `00B0A9A0` |
| `_a.bmp` | `01011040` | `00702970`, `007030F6`, `00875620`, `00875756`, `00875766` |
| `_b.bmp` | `01011048` | `00702970`, `007030F6`, `00875620`, `00875756`, `00875766` |
| `System\Rune\rune_info.lub` | `010125B4` | `0072F5E0`, `0072F843`, `0072F854`, `0072F894`, `0072F923` |
| `System\Rune\collection_info.lub` | `010125D0` | `0072F5E0`, `0072F843`, `0072F854`, `0072F894`, `0072F923` |
| `System\Rune\rune_desc.lub` | `010125F0` | `0072F5E0`, `0072F843`, `0072F854`, `0072F894`, `0072F923` |
| `System\Rune\collection_desc.lub` | `0101260C` | `0072F5E0`, `0072F843`, `0072F854`, `0072F894`, `0072F923` |
| `System\Rune\runeset_info.lub` | `0101262C` | `0072F5E0`, `0072F843`, `0072F854`, `0072F894`, `0072F923` |
| `System\Rune\runeset_desc.lub` | `0101264C` | `0072F5E0`, `0072F843`, `0072F854`, `0072F894`, `0072F923` |
| `System\Rune\runesystem_f.lub` | `0101266C` | `0072F5E0`, `0072F843`, `0072F854`, `0072F894`, `0072F923` |
| `System\Rune\runeset_reward.lub` | `0101268C` | `0072F5E0`, `0072F843`, `0072F854`, `0072F894`, `0072F923` |
| `ru.bmp` | `010310FC` | `008715E0`, `00871EA0`, `0087205C`, `00872182`, `0087228F` |
| `rm.bmp` | `0103110C` | `008715E0`, `0087181E`, `008718F8`, `00871EA0`, `0087205C` |
| `md.bmp` | `01031114` | `008715E0`, `0087181E`, `008718F8`, `00871A0F`, `00871EA0` |
| `ld.bmp` | `0103111C` | `008715E0`, `0087181E`, `008718F8`, `00871A0F`, `00871B09` |
| `rd.bmp` | `01031124` | `008715E0`, `0087181E`, `008718F8`, `00871A0F`, `00871B09` |
