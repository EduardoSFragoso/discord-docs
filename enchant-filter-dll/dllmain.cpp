// Proxy de binkw32.dll para o cliente kRO 2025-07-16.
// Encaminha todas as exportacoes para binkw32_real.dll (DLL original renomeada)
// e adiciona um dropdown de filtro na janela de enchant.
//
// Design: overlay GDI (window WS_POPUP com ComboBox real owner-draw no estilo
// das tabs da UI do jogo), ancorado na linha de tabs da janela de enchant
// (rect da janela: pos +0x1c/+0x20, size +0x14/+0x18, coords client).
// A acao do filtro roda na thread do jogo via hook WH_GETMESSAGE:
//
//   CUIEnchantUI::Setup (0x9c07e0) com o luaIndex encodado
//   filtro*1000000 + grupo — o client decodifica no GetEnchantInfo do
//   EnchantList_f.lub (variantes pre-construidas no LoadAllData).
//
//   Filtro NATIVO (v2): troca de filtro SEM fechar a janela. O Setup
//   (0x9c07e0) re-executado na janela viva limpa os controles do renderer
//   (0x9a70a0) mas NAO limpa a lista de nos de display do page
//   ([wnd+0xe0]+0xd4, std::list MSVC) — re-Setup puro duplica a arma.
//   A troca correta, na thread do jogo:
//     0x7936c0(page+0xd4, sentinela)  — libera nos de dados (com dtors)
//     sentinela->next = sentinela->prev = sentinela; _Mysize = 0
//     0x9b51e0(page)                  — destruir controles antigos (defensivo)
//     0x9c07e0(wnd, lo, hi)           — re-Setup na janela VIVA
//   Janela nunca fecha: sem gate de input ([mgr+0x30]), sem janela zombie,
//   sem latencia de 2 fases. Detalhes: docs/re-janela-enchant.md secao 7.
//
//   UI: o dropdown Win32 permanece APENAS como gatilho visual temporario;
//   a meta final e uma aba nativa na linha de tabs (RE mapeado na secao 7.5
//   do doc: classe de botao 0x9b2990/0x9bae00, clique = vtable+0x3c).
//
// Endereços (exe sem ASLR, base 0x400000):
//   mgr singleton:    dword [0x12550d4]
//   UI root:          0x131f4e8          (ecx das chamadas thiscall)
//   id da janela:     0x2716
//   FindWindow:       0xa47b90   thiscall(ecx=root, push id) -> ptr ou null
//   CreateWindow:     0xa39340   thiscall(ecx=root, push id) -> ptr
//   Setup(lo,hi):     0x9c07e0   thiscall(wnd, push hi, push lo)
//   luaIndex atual:   wnd+0xf8 (lo) / wnd+0xfc (hi)
#define _WIN32_WINNT 0x0501
#include <windows.h>
#include <commctrl.h>
#include <stdarg.h>

#pragma comment(lib, "user32.lib")
#pragma comment(lib, "gdi32.lib")
#pragma comment(lib, "comctl32.lib")

// ---------------------------------------------------------------------------
// Exportacoes encaminhadas para a binkw32 original (renomeada binkw32_real)
// ---------------------------------------------------------------------------

#pragma comment(linker, "/export:_BinkAllocateFrameBuffers@12=binkw32_real._BinkAllocateFrameBuffers@12")
#pragma comment(linker, "/export:_BinkClose@4=binkw32_real._BinkClose@4")
#pragma comment(linker, "/export:_BinkCloseTrack@4=binkw32_real._BinkCloseTrack@4")
#pragma comment(linker, "/export:_BinkControlBackgroundIO@8=binkw32_real._BinkControlBackgroundIO@8")
#pragma comment(linker, "/export:_BinkCopyToBuffer@28=binkw32_real._BinkCopyToBuffer@28")
#pragma comment(linker, "/export:_BinkCopyToBufferRect@44=binkw32_real._BinkCopyToBufferRect@44")
#pragma comment(linker, "/export:_BinkDoFrame@4=binkw32_real._BinkDoFrame@4")
#pragma comment(linker, "/export:_BinkDoFrameAsync@12=binkw32_real._BinkDoFrameAsync@12")
#pragma comment(linker, "/export:_BinkDoFrameAsyncMulti@12=binkw32_real._BinkDoFrameAsyncMulti@12")
#pragma comment(linker, "/export:_BinkDoFrameAsyncWait@8=binkw32_real._BinkDoFrameAsyncWait@8")
#pragma comment(linker, "/export:_BinkDoFramePlane@8=binkw32_real._BinkDoFramePlane@8")
#pragma comment(linker, "/export:_BinkFreeGlobals@0=binkw32_real._BinkFreeGlobals@0")
#pragma comment(linker, "/export:_BinkGetError@0=binkw32_real._BinkGetError@0")
#pragma comment(linker, "/export:_BinkGetFrameBuffersInfo@8=binkw32_real._BinkGetFrameBuffersInfo@8")
#pragma comment(linker, "/export:_BinkGetGPUDataBuffersInfo@8=binkw32_real._BinkGetGPUDataBuffersInfo@8")
#pragma comment(linker, "/export:_BinkGetKeyFrame@12=binkw32_real._BinkGetKeyFrame@12")
#pragma comment(linker, "/export:_BinkGetPlatformInfo@8=binkw32_real._BinkGetPlatformInfo@8")
#pragma comment(linker, "/export:_BinkGetRealtime@12=binkw32_real._BinkGetRealtime@12")
#pragma comment(linker, "/export:_BinkGetRects@4=binkw32_real._BinkGetRects@4")
#pragma comment(linker, "/export:_BinkGetSummary@8=binkw32_real._BinkGetSummary@8")
#pragma comment(linker, "/export:_BinkGetTrackData@8=binkw32_real._BinkGetTrackData@8")
#pragma comment(linker, "/export:_BinkGetTrackID@8=binkw32_real._BinkGetTrackID@8")
#pragma comment(linker, "/export:_BinkGetTrackMaxSize@8=binkw32_real._BinkGetTrackMaxSize@8")
#pragma comment(linker, "/export:_BinkGetTrackType@8=binkw32_real._BinkGetTrackType@8")
#pragma comment(linker, "/export:_BinkGoto@12=binkw32_real._BinkGoto@12")
#pragma comment(linker, "/export:_BinkLogoAddress@0=binkw32_real._BinkLogoAddress@0")
#pragma comment(linker, "/export:_BinkNextFrame@4=binkw32_real._BinkNextFrame@4")
#pragma comment(linker, "/export:_BinkOpen@8=binkw32_real._BinkOpen@8")
#pragma comment(linker, "/export:_BinkOpenDirectSound@4=binkw32_real._BinkOpenDirectSound@4")
#pragma comment(linker, "/export:_BinkOpenMiles@4=binkw32_real._BinkOpenMiles@4")
#pragma comment(linker, "/export:_BinkOpenTrack@8=binkw32_real._BinkOpenTrack@8")
#pragma comment(linker, "/export:_BinkOpenWaveOut@4=binkw32_real._BinkOpenWaveOut@4")
#pragma comment(linker, "/export:_BinkOpenWithOptions@12=binkw32_real._BinkOpenWithOptions@12")
#pragma comment(linker, "/export:_BinkOpenXAudio27@4=binkw32_real._BinkOpenXAudio27@4")
#pragma comment(linker, "/export:_BinkOpenXAudio28@4=binkw32_real._BinkOpenXAudio28@4")
#pragma comment(linker, "/export:_BinkOpenXAudio2@4=binkw32_real._BinkOpenXAudio2@4")
#pragma comment(linker, "/export:_BinkPause@8=binkw32_real._BinkPause@8")
#pragma comment(linker, "/export:_BinkRegisterFrameBuffers@8=binkw32_real._BinkRegisterFrameBuffers@8")
#pragma comment(linker, "/export:_BinkRegisterGPUDataBuffers@8=binkw32_real._BinkRegisterGPUDataBuffers@8")
#pragma comment(linker, "/export:_BinkRequestStopAsyncThread@4=binkw32_real._BinkRequestStopAsyncThread@4")
#pragma comment(linker, "/export:_BinkRequestStopAsyncThreadsMulti@8=binkw32_real._BinkRequestStopAsyncThreadsMulti@8")
#pragma comment(linker, "/export:_BinkService@4=binkw32_real._BinkService@4")
#pragma comment(linker, "/export:_BinkSetError@4=binkw32_real._BinkSetError@4")
#pragma comment(linker, "/export:_BinkSetFileOffset@8=binkw32_real._BinkSetFileOffset@8")
#pragma comment(linker, "/export:_BinkSetFrameRate@8=binkw32_real._BinkSetFrameRate@8")
#pragma comment(linker, "/export:_BinkSetIO@4=binkw32_real._BinkSetIO@4")
#pragma comment(linker, "/export:_BinkSetIOSize@4=binkw32_real._BinkSetIOSize@4")
#pragma comment(linker, "/export:_BinkSetMemory@8=binkw32_real._BinkSetMemory@8")
#pragma comment(linker, "/export:_BinkSetOSFileCallbacks@16=binkw32_real._BinkSetOSFileCallbacks@16")
#pragma comment(linker, "/export:_BinkSetPan@12=binkw32_real._BinkSetPan@12")
#pragma comment(linker, "/export:_BinkSetSimulate@4=binkw32_real._BinkSetSimulate@4")
#pragma comment(linker, "/export:_BinkSetSoundOnOff@8=binkw32_real._BinkSetSoundOnOff@8")
#pragma comment(linker, "/export:_BinkSetSoundSystem2@12=binkw32_real._BinkSetSoundSystem2@12")
#pragma comment(linker, "/export:_BinkSetSoundSystem@8=binkw32_real._BinkSetSoundSystem@8")
#pragma comment(linker, "/export:_BinkSetSoundTrack@8=binkw32_real._BinkSetSoundTrack@8")
#pragma comment(linker, "/export:_BinkSetSpeakerVolumes@20=binkw32_real._BinkSetSpeakerVolumes@20")
#pragma comment(linker, "/export:_BinkSetVideoOnOff@8=binkw32_real._BinkSetVideoOnOff@8")
#pragma comment(linker, "/export:_BinkSetVolume@12=binkw32_real._BinkSetVolume@12")
#pragma comment(linker, "/export:_BinkSetWillLoop@8=binkw32_real._BinkSetWillLoop@8")
#pragma comment(linker, "/export:_BinkShouldSkip@4=binkw32_real._BinkShouldSkip@4")
#pragma comment(linker, "/export:_BinkStartAsyncThread@8=binkw32_real._BinkStartAsyncThread@8")
#pragma comment(linker, "/export:_BinkUtilCPUs@0=binkw32_real._BinkUtilCPUs@0")
#pragma comment(linker, "/export:_BinkUtilFree@4=binkw32_real._BinkUtilFree@4")
#pragma comment(linker, "/export:_BinkUtilMalloc@4=binkw32_real._BinkUtilMalloc@4")
#pragma comment(linker, "/export:_BinkUtilMutexCreate@8=binkw32_real._BinkUtilMutexCreate@8")
#pragma comment(linker, "/export:_BinkUtilMutexDestroy@4=binkw32_real._BinkUtilMutexDestroy@4")
#pragma comment(linker, "/export:_BinkUtilMutexLock@4=binkw32_real._BinkUtilMutexLock@4")
#pragma comment(linker, "/export:_BinkUtilMutexLockTimeOut@8=binkw32_real._BinkUtilMutexLockTimeOut@8")
#pragma comment(linker, "/export:_BinkUtilMutexUnlock@4=binkw32_real._BinkUtilMutexUnlock@4")
#pragma comment(linker, "/export:_BinkWait@4=binkw32_real._BinkWait@4")
#pragma comment(linker, "/export:_BinkWaitStopAsyncThread@4=binkw32_real._BinkWaitStopAsyncThread@4")
#pragma comment(linker, "/export:_BinkWaitStopAsyncThreadsMulti@8=binkw32_real._BinkWaitStopAsyncThreadsMulti@8")
#pragma comment(linker, "/export:_RADTimerRead@0=binkw32_real._RADTimerRead@0")

// ---------------------------------------------------------------------------
// Pontos de entrada do jogo
// ---------------------------------------------------------------------------
typedef void* (__thiscall* FindWindowInRoot_t)(void* root, int id);
typedef int (__thiscall* SetupEnchantUI_t)(void* wnd, unsigned long lo, unsigned long hi);
// limpeza da lista de nos de display do page (docs/re-janela-enchant.md 7.3)
typedef void (__cdecl* EraseListNodes_t)(void* list, void* head);
typedef void (__thiscall* ClearTargetItems_t)(void* page);
typedef void (__thiscall* NotifySubPage_t)(void* subpage);
typedef void (__thiscall* SyncSubPages_t)(void* wnd, void* arg1, void* arg2);
// ciclo nativo de reabertura (usado quando o estado vivo não basta):
typedef void* (__thiscall* CreateById_t)(void* root, int id);
typedef void (__thiscall* CloseById_t)(void* root, int id);
static CreateById_t Game_CreateWindow = (CreateById_t)0x00a39340;
static CloseById_t Game_CloseWindow = (CloseById_t)0x00a2e770;

// UI nativa do combo de filtro (CUIComboBox<CUIComboItem, std::string>)
typedef void* (__cdecl* AllocGame_t)(size_t size);
typedef void (__thiscall* SetPos_t)(void* obj, int x, int y);
typedef void (__thiscall* AttachGame_t)(void* parent, void* child);
typedef void (__thiscall* StdStringCtor_t)(void* str, const char* s);
typedef void (__thiscall* ListScroll_t)(void* list, int pos);
typedef void (__thiscall* ListSetSize_t)(void* list, int w, int h);
typedef int (__thiscall* ComboAddItem_t)(void* combo, const void* str, int update);
typedef void (__thiscall* StdStringDtor_t)(void* str);
typedef void (__thiscall* GroupCtor_t)(void* owner);
typedef void (__thiscall* GroupOnCreate_t)(void* owner, int w, int h);
typedef void (__cdecl* FreeGame_t)(void* ptr, size_t size);
typedef void (__thiscall* StdFuncDestroy_t)(void* functor, int freeIt);
static AllocGame_t Game_Alloc = (AllocGame_t)0x00dbbc4f;
static SetPos_t Game_SetPos = (SetPos_t)0x00a23450;
static AttachGame_t Game_Attach = (AttachGame_t)0x00a1b780;
static StdStringCtor_t Game_StdStringCtor = (StdStringCtor_t)0x004e5330;
static ListScroll_t Game_ListScroll = (ListScroll_t)0x009e3c70;
static ListSetSize_t Game_ListSetSize = (ListSetSize_t)0x009e3570;
static ComboAddItem_t Game_ComboAddItem = (ComboAddItem_t)0x009ebf70;
static StdStringDtor_t Game_StdStringDtor = (StdStringDtor_t)0x004f08f0;
static GroupCtor_t Game_GroupCtor = (GroupCtor_t)0x009ea0d0;
static GroupOnCreate_t Game_GroupOnCreate = (GroupOnCreate_t)0x009dcfd0;
static FreeGame_t Game_Free = (FreeGame_t)0x00dbbc7f;

static const unsigned long K_UIROOT = 0x131f4e8;
static const int K_ENCHANT_WND_ID = 0x2716;

static FindWindowInRoot_t Game_FindWindow = (FindWindowInRoot_t)0x00a47b90;
// Setup: reseta renderer, reconstrói nós, seta [wnd+0xe1]=1 (redraw)
static SetupEnchantUI_t Game_SetupEnchantUI = (SetupEnchantUI_t)0x009c07e0;
// 0x7936c0: apaga nos de dados da std::list (preserva a sentinela);
// 0x9b51e0: destrói os CUITargetItem do vector [page+0xc8..0xcc]
static EraseListNodes_t Game_EraseListNodes = (EraseListNodes_t)0x007936c0;
static ClearTargetItems_t Game_ClearTargetItems = (ClearTargetItems_t)0x009b51e0;
static SyncSubPages_t Game_SyncSubPages = (SyncSubPages_t)0x009bf510;
// 0x6517e0: lookup do container por (lo,hi) no map do mgr (lower_bound);
// se o container existe mas o vetor container+0..+4 está vazio, o Setup
// retorna cedo SEM reconstruir nada (arma/lista somem, janela fica viva)
typedef void* (__thiscall* LookupContainer_t)(void* mgr, unsigned long lo, unsigned long hi);
static LookupContainer_t Game_LookupContainer = (LookupContainer_t)0x006517e0;

// ---------------------------------------------------------------------------
// Estado
// ---------------------------------------------------------------------------
static HWND g_gameHwnd = nullptr;
static DWORD g_gameThreadId = 0;
static HWND g_overlay = nullptr;
static HWND g_combo = nullptr;
static HHOOK g_msgHook = nullptr;
static HFONT g_font = nullptr;
static volatile long g_pendingFilter = -1; // -1 = nada; 0..16 = filtro
static volatile long g_liveApplying = 0; // protege a atualização ao vivo de reentrância
static bool g_tracking = false;
// luaIndex original do grupo (janela recem-aberta pelo servidor, lo < 1000000).
// Necessario porque, apos o primeiro filtro, wnd+0xf8 passa a guardar o
// luaIndex sintetico — "Sem filtro" precisa reabrir com o par original.
static volatile unsigned long g_origLo = 0;
static volatile unsigned long g_origHi = 0;
// reabertura em 2 fases (v10): fechar e recriar no MESMO callback do hook
// trava a UI (a janela morre com mensagem em processamento). Fase 1 fecha;
// alguns callbacks depois, a fase 2 recria + Setup + libera o gate.
static volatile long g_recreatePhase = 0; // 0 = nada; 1 = aguardando recriar
static unsigned long g_rLo = 0, g_rHi = 0;
static int g_rTicks = 0;

// combo nativo: o jogo dono dos controles; não liberamos manualmente.
static void* g_nativeOwner = nullptr;
static void* g_nativeCombo = nullptr;
static void* g_nativeList = nullptr;
static void* g_nativeWnd = nullptr;
static int g_nativeLastSel = -1;
static bool g_nativeIgnoreInitialSel = false;
static int g_nativeComboSerial = 0;
static const char* g_nativeNames[] = {
	"No filter", "Status", "Attack", "Defense", "Cast/Delay", "HP/SP",
	"Size/Race/Element", "Swordsman", "Merchant", "Thief", "Archer",
	"Mage", "Priest/Monk", "Taekwon/Star Gladiator", "Ninja/Kagerou",
	"Gunslinger", "Summoner"
};

// ---------------------------------------------------------------------------
// Log de diagnostico (no diretorio do exe do jogo)
// ---------------------------------------------------------------------------
static void ProxyLog(const char* fmt, ...)
{
	char buf[1024];
	va_list args;
	va_start(args, fmt);
	wvsprintfA(buf, fmt, args);
	va_end(args);

	char path[MAX_PATH];
	GetModuleFileNameA(nullptr, path, MAX_PATH);
	int len = lstrlenA(path);
	while (len > 0 && path[len - 1] != '\\') len--;
	path[len] = '\0';
	lstrcatA(path, "enchant_proxy.log");

	char line[1100];
	int n = wsprintfA(line, "[%08lu] %s\r\n", GetTickCount(), buf);
	HANDLE h = CreateFileA(path, FILE_APPEND_DATA, FILE_SHARE_READ, nullptr,
		OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, nullptr);
	if (h != INVALID_HANDLE_VALUE) {
		DWORD written = 0;
		WriteFile(h, line, n, &written, nullptr);
		CloseHandle(h);
	}
}

// numero de itens do vetor container+0..+4 (begin/end)
static unsigned long ContainerCount(void* container)
{
	if (!container) return 0;
	unsigned long* v = (unsigned long*)container;
	if (v[1] < v[0]) return 0;
	return (v[1] - v[0]) / 4;
}

// (removido: notify incondicional crashava — usar Game_SyncSubPages)

// dword em container+offset (0 se container nulo)
static unsigned long Hdr(void* container, unsigned long off)
{
	return container ? *(unsigned long*)((char*)container + off) : 0;
}

// limpa o page e re-executa o Setup na janela viva; loga o estado resultante.
// modo: 0 = sem clear (duplicacao esperada), 1 = so ClearTargetItems,
//       2 = so erase da lista, 3 = clear completo
static void ClearAndSetup(void* wnd, void* page, unsigned long lo, unsigned long hi,
	const char* tag, int modo)
{
	void** listHead = (void**)((char*)page + 0xd4);
	void* sentinel = *listHead;
	unsigned long* size = (unsigned long*)((char*)page + 0xd8);
	if ((modo == 2 || modo == 3) && sentinel && *size > 0) {
		Game_EraseListNodes(listHead, sentinel);
		// sentinela self-linked: no+0 = prev, no+4 = next
		((unsigned long*)sentinel)[0] = (unsigned long)sentinel;
		((unsigned long*)sentinel)[1] = (unsigned long)sentinel;
		*size = 0;
	}
	if (modo == 1 || modo == 3)
		Game_ClearTargetItems(page);
	Game_SetupEnchantUI(wnd, lo, hi);
	ProxyLog(
		"setup %s modo=%d par=(%lu,%lu) pos: size=%lu vec=%lu container=%p n=%lu",
		tag, modo, lo, hi,
		*(unsigned long*)((char*)page + 0xd8),
		((*(unsigned long*)((char*)page + 0xcc)
			- *(unsigned long*)((char*)page + 0xc8)) / 4),
		*(void**)((char*)wnd + 0x100),
		ContainerCount(*(void**)((char*)wnd + 0x100)));
}

// conta nos da registry de scripts em [0x15fa3c0]+0x16f0 (lista circular:
// [head]=primeiro, no+0 = proximo, ate voltar ao head) e quantos tem flag
// [+0x64]==1 (criterio do 0xd5a8a0 com flag=1)
static void LogRegistry(const char* tag)
{
	void* L = (void*)0x15fa3c0;
	void* head = *(void**)((char*)L + 0x16f0);
	if (!head) { ProxyLog("registry %s: head nulo", tag); return; }
	unsigned long total = 0, ativos = 0;
	void* no = *(void**)head;
	while (no && no != head && total < 10000) {
		total++;
		if (*(unsigned char*)((char*)no + 0x64) == 1) ativos++;
		no = *(void**)no;
	}
	ProxyLog("registry %s: total=%lu ativos(flag=1)=%lu", tag, total, ativos);
}

struct FilterDef { const wchar_t* name; unsigned long code; };
static const FilterDef g_filters[] = {
	{ L"No filter (all)",                 0  },
	{ L"Status (Str/Agi/Vit/Int/Dex/Luk)",1  },
	{ L"Attack",                          2  },
	{ L"Defense",                         3  },
	{ L"Cast/Delay",                      4  },
	{ L"HP/SP",                           5  },
	{ L"Size/Race/Element",               6  },
	{ L"Swordsman",                       7  },
	{ L"Merchant",                        8  },
	{ L"Thief",                           9  },
	{ L"Archer",                          10 },
	{ L"Mage",                            11 },
	{ L"Priest/Monk",                     12 },
	{ L"Taekwon/Star Gladiator",          13 },
	{ L"Ninja/Kagerou",                   14 },
	{ L"Gunslinger",                      15 },
	{ L"Summoner",                        16 },
};
static const int g_nFilters = sizeof(g_filters) / sizeof(g_filters[0]);

// ---------------------------------------------------------------------------
// Combo nativo: cria o controle do jogo, popula a lista de dados e anexa à
// janela de enchant. A seleção é lida por PollNativeCombo no hook.
// ---------------------------------------------------------------------------
// Remove o combo da lista de filhos do CUIGroupSkin antes de anexá-lo a outra
// janela. Os nós de CUIControl+0x50 têm next/prev em +0/+4 e o filho em +8.
static void DetachChild(void* parent, void* child)
{
	char* listObj = (char*)parent + 0x50;
	void* sentinel = *(void**)listObj;
	if (!sentinel) return;

	void* node = *(void**)sentinel;
	for (int guard = 0; node && node != sentinel && guard < 1000; ++guard) {
		void* next = *(void**)node;
		if (*(void**)((char*)node + 8) == child) {
			void* prev = *(void**)((char*)node + 4);
			*(void**)prev = next;
			*(void**)((char*)next + 4) = prev;
			*(int*)(listObj + 4) -= 1;
			Game_Free(node, 0xc);
			break;
		}
		node = next;
	}
	*(void**)((char*)child + 0x10) = nullptr;
}

// Libera o functor instalado em um std::function do jogo e deixa o controle
// sem callback. O flag segue o cleanup nativo: external = functor != stdfunc.
static void ClearStdFunction(void* stdfunc)
{
	void** slot = (void**)((char*)stdfunc + 0x24);
	void* functor = *slot;
	ProxyLog("combo nativo clear callback stdfunc=%p functor=%p external=%d",
		stdfunc, functor, functor && functor != stdfunc);
	if (functor) {
		void** vft = *(void***)functor;
		if (vft && vft[4]) {
			StdFuncDestroy_t destroy = (StdFuncDestroy_t)vft[4];
			destroy(functor, functor != stdfunc);
		}
		*slot = nullptr;
	}
}

static void NativePopulateList(void* combo, void* list)
{
	void** dataPtr = (void**)((char*)list + 0xd4);
	void* sentinel = *dataPtr;
	if (!sentinel) return;

	for (int i = 0; i < g_nFilters; i++) {
		// CUIComboBox<CUIComboItem, std::string>::AddItem (0x9ebf70):
		// copia o std::string para um nó de 0x20 bytes e mantém links/count.
		unsigned char str[0x18] = {};
		Game_StdStringCtor(str, g_nativeNames[i]);
		Game_ComboAddItem(combo, str, 0);
		Game_StdStringDtor(str);
	}

	// O owner nativo já instalou os callbacks com o capture correto; não
	// sobrescrevemos combo+0xa0/+0xc8 ou list+0x110 aqui.
	int itemHeight = *(int*)((char*)list + 0xb8);
	int listWidth = *(int*)((char*)list + 0x14);
	if (itemHeight > 0)
		Game_ListSetSize(list, listWidth, g_nFilters * itemHeight);
	Game_ListScroll(list, 0);

	ProxyLog("combo nativo cb134=%p selected=%d flags=%d,%d",
		*(void**)((char*)list + 0x134), *(int*)((char*)list + 0xdc),
		*(unsigned char*)((char*)list + 0xe0),
		*(unsigned char*)((char*)list + 0xe1));
	void* visible = *(void**)((char*)list + 0xc8);
	void* visibleEnd = *(void**)((char*)list + 0xcc);
	for (int j = 0; visible && visibleEnd && (char*)visible < (char*)visibleEnd && j < 20;
		++j, visible = (char*)visible + 4) {
		void* item = *(void**)visible;
		if (item) {
			void* textControl = *(void**)((char*)item + 0xe8);
			const char* text = textControl ? (const char*)textControl + 0x80
				: (const char*)item + 0x80;
			ProxyLog("combo nativo visível %d item=%p controle=%p text=%.16s",
				j, item, textControl, text);
		}
	}

	void* first = *(void**)sentinel;
	void* last = *(void**)((char*)sentinel + 4);
	ProxyLog("combo nativo lista count=%d dims=%d,%d vec=%d sentinel=%p first=%p last=%p next=%p prev=%p",
		*(int*)((char*)list + 0xd8),
		*(int*)((char*)list + 0xb4), *(int*)((char*)list + 0xb8),
		(*(int*)((char*)list + 0xcc) - *(int*)((char*)list + 0xc8)) / 4,
		sentinel, first, last,
		first ? *(void**)first : nullptr,
		first ? *(void**)((char*)first + 4) : nullptr);

	void* it = first;
	for (int j = 0; j < 20 && it && it != sentinel; ++j) {
		ProxyLog("combo nativo no %d addr=%p next=%p prev=%p", j, it,
			*(void**)it, *(void**)((char*)it + 4));
		it = *(void**)it;
	}
	ProxyLog("combo nativo lista fim it=%p", it);
}

static void EnsureNativeCombo(void* wnd)
{
	if (!wnd) {
		g_nativeOwner = nullptr;
		g_nativeCombo = nullptr;
		g_nativeList = nullptr;
		g_nativeWnd = nullptr;
		g_nativeLastSel = -1;
		g_nativeIgnoreInitialSel = false;
		return;
	}
	if (g_nativeCombo && g_nativeWnd == wnd) return;

	g_nativeOwner = nullptr;
	g_nativeCombo = nullptr;
	g_nativeList = nullptr;
	g_nativeWnd = nullptr;

	// Cria o CUIGroupSkin nativo para executar todo o OnCreate, incluindo a
	// inicialização posterior ao Create e os callbacks com capture do owner.
	void* owner = Game_Alloc(0x88);
	if (!owner) return;
	Game_GroupCtor(owner);
	Game_GroupOnCreate(owner, 0, 0);

	void* combo = *(void**)((char*)owner + 0x84);
	if (!combo) return;
	// O lambda1 do CUIGroupSkin executa lógica de group settings e crashou em
	// alguns filtros. A seleção do filtro fica no PollNativeCombo; os lambdas
	// de texto em combo+0xc8 e list+0x110 são preservados.
	ClearStdFunction((char*)combo + 0xa0);
	void* list = *(void**)((char*)combo + 0x8c);
	if (!list) return;
	NativePopulateList(combo, list);

	DetachChild(owner, combo);
	Game_Attach(wnd, combo);
	// Imediatamente à direita de Reset na strip (225,18): Reset termina em 468.
	Game_SetPos(combo, 468, 18);

	g_nativeOwner = owner;
	g_nativeCombo = combo;
	g_nativeList = list;
	g_nativeWnd = wnd;
	g_nativeLastSel = *(int*)((char*)list + 0xdc);
	g_nativeIgnoreInitialSel = (g_nativeLastSel == -1 && g_nativeComboSerial == 0);
	g_nativeComboSerial++;
	ProxyLog("combo nativo owner=%p combo=%p list=%p count=%d sel=%d size=%d,%d pos=%d,%d",
		owner, combo, list, *(int*)((char*)list + 0xd8), g_nativeLastSel,
		*(int*)((char*)combo + 0x14), *(int*)((char*)combo + 0x18),
		*(int*)((char*)combo + 0x1c), *(int*)((char*)combo + 0x20));
}

static void PollNativeCombo(void)
{
	if (!g_nativeList) return;
	int sel = *(int*)((char*)g_nativeList + 0xdc);
	if (sel == g_nativeLastSel) return;
	if (g_nativeIgnoreInitialSel) {
		g_nativeIgnoreInitialSel = false;
		if (sel == 0) {
			g_nativeLastSel = sel;
			ProxyLog("combo nativo selecao inicial ignorada=%d", sel);
			return;
		}
		ProxyLog("combo nativo selecao inicial nao vazia=%d", sel);
	}
	g_nativeLastSel = sel;
	ProxyLog("combo nativo selecao=%d", sel);
	if (sel >= 0 && sel < g_nFilters)
		InterlockedExchange(&g_pendingFilter, (long)sel);
}

// ---------------------------------------------------------------------------
// Candidato de atualização ao vivo: preserva controles e usa o item selecionado
// nativo como arg1 do sync. Não há fallback automático para close/recreate.
// ---------------------------------------------------------------------------
static void* FindSelectedChild(void* page)
{
	if (!page) return nullptr;
	char* begin = *(char**)((char*)page + 0xc8);
	char* end = *(char**)((char*)page + 0xcc);
	int selected = *(int*)((char*)page + 0xdc);
	int count = *(int*)((char*)page + 0xd8);
	if (!begin || !end || end < begin || selected < 0 || selected >= count)
		return nullptr;

	// O vector é pequeno; o limite evita percorrer memória corrompida.
	for (char* p = begin; p < end && p < begin + 256; p += 4) {
		void* child = *(void**)p;
		if (!child) continue;
		int index = *(int*)((char*)child + 0x94);
		void* game = *(void**)((char*)child + 0xe8);
		ProxyLog("live candidate filho=%p idx=%d game=%p sel=%d count=%d",
			child, index, game, selected, count);
		if (index == selected && game) return child;
	}
	return nullptr;
}

struct LiveApplyScope {
	LiveApplyScope() { g_liveApplying = 1; }
	~LiveApplyScope() { g_liveApplying = 0; }
};

static void TryLiveFilter(void* wnd, unsigned long lo, unsigned long hi, long filtro)
{
	if (!wnd) return;
	LiveApplyScope scope;
	void* page = *(void**)((char*)wnd + 0xe0);
	if (!page) {
		ProxyLog("live candidate: page nulo");
		return;
	}

	ProxyLog("live candidate inicio filtro=%ld page=%p vec=%p,%p sel=%d count=%lu",
		filtro, page, *(void**)((char*)page + 0xc8),
		*(void**)((char*)page + 0xcc), *(int*)((char*)page + 0xdc),
		*(unsigned long*)((char*)page + 0xd8));
	// Não modifica nada se não existir um arg1 nativo válido antes do Setup.
	if (!FindSelectedChild(page)) {
		ProxyLog("live candidate: nenhum filho selecionado válido antes; filtro=%ld",
			filtro);
		return;
	}

	void** listHead = (void**)((char*)page + 0xd4);
	void* sentinel = *listHead;
	unsigned long* size = (unsigned long*)((char*)page + 0xd8);
	ProxyLog("live candidate antes filtro=%ld page=%p size=%lu sel=%d wnd58=%d",
		filtro, page, *size, *(int*)((char*)page + 0xdc),
		*(unsigned char*)((char*)wnd + 0x58));

	if (sentinel && *size > 0) {
		Game_EraseListNodes(listHead, sentinel);
		((unsigned long*)sentinel)[0] = (unsigned long)sentinel;
		((unsigned long*)sentinel)[1] = (unsigned long)sentinel;
		*size = 0;
	}
	// NÃO chamar ClearTargetItems: ele destrói o arg1 nativo.
	int setupRet = Game_SetupEnchantUI(wnd, lo, hi);
	void* current = Game_FindWindow((void*)K_UIROOT, K_ENCHANT_WND_ID);
	if (current != wnd) {
		ProxyLog("live candidate: Setup ret=%d e wnd mudou %p -> %p",
			setupRet, wnd, current);
		return;
	}
	if (!*(void**)((char*)wnd + 0x100) || *(void**)((char*)wnd + 0xe0) != page) {
		ProxyLog("live candidate: Setup invalidou container/page ret=%d", setupRet);
		return;
	}

	void* child = FindSelectedChild(page);
	if (!child) {
		ProxyLog("live candidate: nenhum filho válido após Setup; sync não chamado");
		return;
	}
	ProxyLog("live candidate sync child=%p lo=%lu hi=%lu wnd58=%d",
		child, lo, hi, *(unsigned char*)((char*)wnd + 0x58));
	Game_SyncSubPages(wnd, child, nullptr);
	ProxyLog("live candidate fim size=%lu sel=%d wnd58=%d",
		*(unsigned long*)((char*)page + 0xd8),
		*(int*)((char*)page + 0xdc), *(unsigned char*)((char*)wnd + 0x58));
}

// ---------------------------------------------------------------------------
// Hook WH_GETMESSAGE: roda na thread do jogo quando ela bombeia mensagens.
// Executa acao pendente (troca de filtro) no contexto correto.
// ---------------------------------------------------------------------------
static LRESULT CALLBACK GameMsgHook(int code, WPARAM wParam, LPARAM lParam)
{
	if (code >= 0) {
		void* wnd = Game_FindWindow((void*)K_UIROOT, K_ENCHANT_WND_ID);
		EnsureNativeCombo(wnd);
		PollNativeCombo();

		// fase 2 da reabertura: janela ja fechou, recriar com a variante
		if (g_recreatePhase == 1) {
			if (!wnd) {
				if (++g_rTicks >= 5) {
					void* nw = Game_CreateWindow((void*)K_UIROOT,
						K_ENCHANT_WND_ID);
					if (nw) {
						Game_SetupEnchantUI(nw, g_rLo, g_rHi);
						void* mgr2 = *(void**)0x12550d4;
						if (mgr2)
							*(unsigned char*)((char*)mgr2 + 0x30) = 0;
						ProxyLog("filtro v10 fase2 alvo=(%lu,%lu)", g_rLo,
							g_rHi);
					}
					else {
						ProxyLog("filtro v10 fase2: falha ao recriar");
					}
					g_recreatePhase = 0;
				}
			}
			else if (++g_rTicks > 60) {
				// janela reapareceu por conta propria — aborta
				g_recreatePhase = 0;
				ProxyLog("filtro v10: fase2 abortada (janela viva)");
			}
		}

		// captura o luaIndex original sempre que a janela esta limpa
		if (wnd) {
			unsigned long lo = *(unsigned long*)((char*)wnd + 0xf8);
			if (lo < 1000000ul && lo != g_origLo) {
				g_origLo = lo;
				g_origHi = *(unsigned long*)((char*)wnd + 0xfc);
				ProxyLog("captura orig lo=%lu hi=%lu", lo, g_origHi);
			}
			// NOTA (v12 revertida): manter luaIndex real + container variante
			// na sub0 deixou o estado inconsistente e o refresh 0x9c03a0
			// crashou na seleção da arma. O índice sintético segue sendo
			// enviado; quem normaliza é o SERVIDOR (handler do CZ 0xb9c).
		}

		if (g_pendingFilter >= 0 && !g_liveApplying) {
			long filtro = g_pendingFilter;
			g_pendingFilter = -1;
			unsigned long origLo = g_origLo;
			unsigned long origHi = g_origHi;
			if (!origLo && wnd) { // fallback: grupo atual da janela
				origLo = *(unsigned long*)((char*)wnd + 0xf8) % 1000000ul;
				origHi = *(unsigned long*)((char*)wnd + 0xfc);
				ProxyLog("fallback orig lo=%lu hi=%lu", origLo, origHi);
			}
			unsigned long targetLo, targetHi;
			if (filtro == 0) {
				targetLo = origLo;
				targetHi = origHi;
			}
			else {
				targetLo = (unsigned long)filtro * 1000000ul + origLo % 1000000ul;
				targetHi = 0;
			}
			if (wnd && origLo) {
				TryLiveFilter(wnd, targetLo, targetHi, filtro);
			}
			else {
				ProxyLog("acao ignorada (wnd=%p origLo=%lu)", wnd, origLo);
			}
		}
	}
	return CallNextHookEx(g_msgHook, code, wParam, lParam);
}

// ---------------------------------------------------------------------------
// Overlay: WS_POPUP com ComboBox owner-draw no estilo das tabs da UI do jogo
// ---------------------------------------------------------------------------
// subclassacao: o combo e a ComboLBox tem cursor de classe do Windows;
// ao interceptar WM_SETCURSOR, o cursor do jogo (setado na janela do jogo)
// persiste sobre o dropdown
static WNDPROC g_comboProcOrig = nullptr;
static WNDPROC g_listProcOrig = nullptr;

static LRESULT CALLBACK KeepCursorProc(HWND hwnd, UINT msg, WPARAM wParam,
	LPARAM lParam)
{
	WNDPROC orig = (hwnd == g_combo) ? g_comboProcOrig : g_listProcOrig;
	if (msg == WM_SETCURSOR)
		return TRUE;
	return CallWindowProcW(orig, hwnd, msg, wParam, lParam);
}

static void SubclassList()
{
	if (g_listProcOrig || !g_combo)
		return;
	COMBOBOXINFO ci = { sizeof(ci) };
	if (GetComboBoxInfo(g_combo, &ci) && ci.hwndList) {
		g_listProcOrig = (WNDPROC)SetWindowLongPtrW(ci.hwndList, GWLP_WNDPROC,
			(LONG_PTR)KeepCursorProc);
	}
}

static const int K_COMBO_W = 200;
static const int K_COMBO_ITEM_H = 22;
static const int K_COMBO_CLOSED_H = 24;
// paleta extraida dos bmps da EnchantUI (tab_enc_*_out/select.bmp):
// borda das tabs, fundo de tab inativa, branco (tab ativa) e azul da seta
static const COLORREF K_BG_CLOSED = RGB(210, 221, 241);
static const COLORREF K_BG_LIST = RGB(247, 247, 247);
static const COLORREF K_BG_SEL = RGB(255, 255, 255);
static const COLORREF K_BORDER = RGB(153, 174, 217);
static const COLORREF K_ARROW = RGB(123, 133, 158);
static const COLORREF K_TEXT = RGB(60, 70, 95);

static HBRUSH BrushOf(COLORREF c)
{
	static HBRUSH closed = nullptr, list = nullptr, sel = nullptr;
	if (c == K_BG_CLOSED) {
		if (!closed) closed = CreateSolidBrush(c);
		return closed;
	}
	if (c == K_BG_LIST) {
		if (!list) list = CreateSolidBrush(c);
		return list;
	}
	if (!sel) sel = CreateSolidBrush(c);
	return sel;
}

static void DrawBorder(HDC hdc, const RECT* rc)
{
	HPEN pen = CreatePen(PS_SOLID, 1, K_BORDER);
	HGDIOBJ open_ = SelectObject(hdc, pen);
	HGDIOBJ obr = SelectObject(hdc, GetStockObject(NULL_BRUSH));
	Rectangle(hdc, rc->left, rc->top, rc->right, rc->bottom);
	SelectObject(hdc, open_);
	SelectObject(hdc, obr);
	DeleteObject(pen);
}

static void DrawArrow(HDC hdc, const RECT* rc)
{
	int cx = rc->right - 14;
	int cy = (rc->top + rc->bottom) / 2 + 1;
	POINT pts[3] = { {cx - 5, cy - 2}, {cx + 5, cy - 2}, {cx, cy + 3} };
	HBRUSH b = CreateSolidBrush(K_ARROW);
	HGDIOBJ op = SelectObject(hdc, GetStockObject(NULL_PEN));
	HGDIOBJ ob = SelectObject(hdc, b);
	Polygon(hdc, pts, 3);
	SelectObject(hdc, op);
	SelectObject(hdc, ob);
	DeleteObject(b);
}

static void DrawComboItem(const DRAWITEMSTRUCT* dis)
{
	bool fechado = (dis->itemID == (UINT)-1);
	COLORREF bg = fechado ? K_BG_CLOSED
		: (dis->itemState & ODS_SELECTED ? K_BG_SEL : K_BG_LIST);
	FillRect(dis->hDC, &dis->rcItem, BrushOf(bg));

	wchar_t txt[128];
	txt[0] = L'\0';
	if (!fechado)
		SendMessageW(g_combo, CB_GETLBTEXT, dis->itemID, (LPARAM)txt);

	HFONT of = (HFONT)SelectObject(dis->hDC, g_font);
	SetBkMode(dis->hDC, TRANSPARENT);
	SetTextColor(dis->hDC, K_TEXT);
	if (txt[0]) {
		RECT tr = dis->rcItem;
		if (fechado) {
			// texto centrado, como nas tabs do jogo
			tr.left += 4;
			tr.right -= 18;
			DrawTextW(dis->hDC, txt, -1, &tr,
				DT_SINGLELINE | DT_VCENTER | DT_CENTER | DT_END_ELLIPSIS);
		}
		else {
			tr.left += 8;
			DrawTextW(dis->hDC, txt, -1, &tr,
				DT_SINGLELINE | DT_VCENTER | DT_END_ELLIPSIS);
		}
	}
	SelectObject(dis->hDC, of);

	if (fechado) {
		DrawArrow(dis->hDC, &dis->rcItem);
		DrawBorder(dis->hDC, &dis->rcItem);
	}
}

static LRESULT CALLBACK OverlayProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam)
{
	switch (msg) {
	case WM_MEASUREITEM: {
		MEASUREITEMSTRUCT* mi = (MEASUREITEMSTRUCT*)lParam;
		if (mi->CtlType == ODT_COMBOBOX)
			mi->itemHeight = K_COMBO_ITEM_H;
		return TRUE;
	}
	case WM_DRAWITEM: {
		DRAWITEMSTRUCT* dis = (DRAWITEMSTRUCT*)lParam;
		if (dis->CtlType == ODT_COMBOBOX) {
			DrawComboItem(dis);
			return TRUE;
		}
		break;
	}
	case WM_CTLCOLORLISTBOX:
		return (LRESULT)BrushOf(K_BG_LIST);
	case WM_SETCURSOR:
		// mantém o cursor do jogo (o DefWindowProc imporia o cursor da classe)
		return TRUE;
	case WM_COMMAND:
		if (HIWORD(wParam) == CBN_SELCHANGE && (HWND)lParam == g_combo) {
			int sel = (int)SendMessage(g_combo, CB_GETCURSEL, 0, 0);
			if (sel >= 0 && sel < g_nFilters)
				InterlockedExchange(&g_pendingFilter, (long)g_filters[sel].code);
		}
		else if (HIWORD(wParam) == CBN_DROPDOWN && (HWND)lParam == g_combo) {
			SubclassList(); // a lista do combo e criada pelo sistema
		}
		return 0;
	case WM_DESTROY:
		g_combo = nullptr;
		g_overlay = nullptr;
		g_comboProcOrig = nullptr;
		g_listProcOrig = nullptr;
		return 0;
	}
	return DefWindowProcW(hwnd, msg, wParam, lParam);
}

// Screen pos do overlay a partir da rect da janela de enchant
// (pos = wnd+0x1c/+0x20, size = wnd+0x14/+0x18, em coords client)
static bool EnchantOverlayPos(void* wnd, POINT* pt)
{
	long ww = *(long*)((char*)wnd + 0x14);
	long wh = *(long*)((char*)wnd + 0x18);
	long wx = *(long*)((char*)wnd + 0x1c);
	long wy = *(long*)((char*)wnd + 0x20);
	if (ww <= 100 || ww > 4096 || wh <= 100 || wh > 4096)
		return false;
	// na linha de tabs (wy+23..43), alinhado a direita da janela
	pt->x = wx + ww - K_COMBO_W - 8;
	pt->y = wy + 22;
	return ClientToScreen(g_gameHwnd, pt) != FALSE;
}

static void CreateOverlay(void* wnd)
{
	if (g_overlay) return;
	WNDCLASSEXW wc = { sizeof(wc) };
	wc.lpfnWndProc = OverlayProc;
	wc.hInstance = GetModuleHandleW(nullptr);
	wc.lpszClassName = L"VibeEnchantFilter";
	wc.hCursor = nullptr; // mantem o cursor do jogo (WM_SETCURSOR tratado)
	RegisterClassExW(&wc);

	POINT pt;
	if (!EnchantOverlayPos(wnd, &pt)) {
		RECT rc;
		GetClientRect(g_gameHwnd, &rc);
		pt.x = rc.right - K_COMBO_W - 12;
		pt.y = rc.top + rc.bottom * 22 / 100;
		ClientToScreen(g_gameHwnd, &pt);
	}

	g_overlay = CreateWindowExW(
		WS_EX_TOPMOST | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE,
		L"VibeEnchantFilter", L"", WS_POPUP,
		pt.x, pt.y, K_COMBO_W, K_COMBO_CLOSED_H,
		nullptr, nullptr, wc.hInstance, nullptr);
	if (!g_overlay) return;

	g_font = CreateFontW(-14, 0, 0, 0, FW_BOLD, 0, 0, 0, DEFAULT_CHARSET,
		OUT_DEFAULT_PRECIS, CLIP_DEFAULT_PRECIS, CLEARTYPE_QUALITY,
		DEFAULT_PITCH, L"Arial");
	// altura do combo = fechado + 17 itens (define a extensao do dropdown)
	g_combo = CreateWindowExW(
		0, L"COMBOBOX", L"",
		WS_CHILD | WS_VISIBLE | CBS_DROPDOWNLIST | CBS_OWNERDRAWFIXED |
		CBS_HASSTRINGS,
		0, 0, K_COMBO_W, K_COMBO_CLOSED_H + g_nFilters * K_COMBO_ITEM_H,
		g_overlay, nullptr, wc.hInstance, nullptr);
	SendMessage(g_combo, WM_SETFONT, (WPARAM)g_font, TRUE);
	g_comboProcOrig = (WNDPROC)SetWindowLongPtrW(g_combo, GWLP_WNDPROC,
		(LONG_PTR)KeepCursorProc);
	for (int i = 0; i < g_nFilters; i++)
		SendMessageW(g_combo, CB_ADDSTRING, 0, (LPARAM)g_filters[i].name);
	SendMessage(g_combo, CB_SETCURSEL, 0, 0);
	ShowWindow(g_overlay, SW_SHOWNOACTIVATE);
}

static void UpdateOverlay()
{
	return; // overlay Win32 desativado: o filtro usa o combo nativo do jogo
	void* wnd = Game_FindWindow((void*)K_UIROOT, K_ENCHANT_WND_ID);
	if (wnd && !g_tracking) {
		g_tracking = true;
		CreateOverlay(wnd);
	}
	else if (!wnd && g_tracking) {
		g_tracking = false;
		if (g_overlay) { DestroyWindow(g_overlay); g_overlay = nullptr; g_combo = nullptr; }
	}
	if (wnd && g_overlay) {
		// esconde quando o jogo nao esta em primeiro plano (alt-tab)
		BOOL fg = (GetForegroundWindow() == g_gameHwnd);
		if (fg != IsWindowVisible(g_overlay))
			ShowWindow(g_overlay, fg ? SW_SHOWNOACTIVATE : SW_HIDE);
		// acompanha a janela de enchant
		POINT pt;
		if (!EnchantOverlayPos(wnd, &pt)) {
			RECT rc;
			GetClientRect(g_gameHwnd, &rc);
			pt.x = rc.right - K_COMBO_W - 12;
			pt.y = rc.top + rc.bottom * 22 / 100;
			ClientToScreen(g_gameHwnd, &pt);
		}
		RECT ro;
		GetWindowRect(g_overlay, &ro);
		if (ro.left != pt.x || ro.top != pt.y)
			SetWindowPos(g_overlay, HWND_TOPMOST, pt.x, pt.y, 0, 0,
				SWP_NOSIZE | SWP_NOACTIVATE);
	}
}

// ---------------------------------------------------------------------------
// Inicializacao (thread da DLL)
// ---------------------------------------------------------------------------
struct EnumCtx { DWORD pid; HWND hwnd; };
static BOOL CALLBACK EnumProc(HWND hwnd, LPARAM lp)
{
	EnumCtx* ctx = (EnumCtx*)lp;
	DWORD pid = 0;
	GetWindowThreadProcessId(hwnd, &pid);
	if (pid == ctx->pid && GetWindow(hwnd, GW_OWNER) == nullptr
		&& IsWindowVisible(hwnd)) {
		wchar_t cls[64];
		GetClassNameW(hwnd, cls, 64);
		// ignora janelas auxiliares conhecidas
		if (wcscmp(cls, L"IME") != 0) {
			ctx->hwnd = hwnd;
			return FALSE;
		}
	}
	return TRUE;
}

static DWORD WINAPI InitThread(LPVOID)
{
	// log fresco por sessao
	{
		char path[MAX_PATH];
		GetModuleFileNameA(nullptr, path, MAX_PATH);
		int len = lstrlenA(path);
		while (len > 0 && path[len - 1] != '\\') len--;
		path[len] = '\0';
		lstrcatA(path, "enchant_proxy.log");
		DeleteFileA(path);
		ProxyLog("proxy iniciada");
	}

	// aguarda a janela principal do jogo
	for (int i = 0; i < 600; i++) {
		Sleep(500);
		EnumCtx ctx = { GetCurrentProcessId(), nullptr };
		EnumWindows(EnumProc, (LPARAM)&ctx);
		if (ctx.hwnd) {
			g_gameHwnd = ctx.hwnd;
			break;
		}
	}
	if (!g_gameHwnd) return 1;
	g_gameThreadId = GetWindowThreadProcessId(g_gameHwnd, nullptr);
	ProxyLog("janela do jogo encontrada: hwnd=%p thread=%lu",
		g_gameHwnd, g_gameThreadId);

	// hook de mensagens da thread do jogo (executa acoes pendentes)
	g_msgHook = SetWindowsHookExW(WH_GETMESSAGE, GameMsgHook,
		GetModuleHandleW(nullptr), g_gameThreadId);

	// loop do overlay: o overlay so existe enquanto a janela de enchant estiver aberta
	for (;;) {
		MSG msg;
		while (PeekMessageW(&msg, nullptr, 0, 0, PM_REMOVE)) {
			if (msg.message == WM_QUIT) return 0;
			TranslateMessage(&msg);
			DispatchMessageW(&msg);
		}
		UpdateOverlay();
		Sleep(50);
	}
}

BOOL APIENTRY DllMain(HMODULE hModule, DWORD reason, LPVOID)
{
	if (reason == DLL_PROCESS_ATTACH) {
		DisableThreadLibraryCalls(hModule);
		CloseHandle(CreateThread(nullptr, 0, InitThread, nullptr, 0, nullptr));
	}
	else if (reason == DLL_PROCESS_DETACH) {
		if (g_msgHook) UnhookWindowsHookEx(g_msgHook);
	}
	return TRUE;
}
