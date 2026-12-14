// Proxy de binkw32.dll para o cliente kRO 2025-07-16.
// Encaminha todas as exportacoes para binkw32_real.dll (DLL original renomeada)
// e adiciona um dropdown de filtro na janela de enchant.
//
// Design: overlay GDI (window WS_POPUP com ComboBox real) ancorado na area
// do cliente, sem hooks D3D. A acao do filtro roda na thread do jogo via
// hook WH_GETMESSAGE, chamando CUIEnchantUI::Setup (0x9c07e0) com o
// luaIndex encodado filtro*1000000 + grupo — mesmo formato do mecanismo
// de pseudo-orbes do rAthena.
//
// Endereços (exe sem ASLR, base 0x400000):
//   mgr singleton:    dword [0x12550d4]  (nao usado diretamente)
//   UI root:          0x131f4e8          (ecx das chamadas thiscall)
//   id da janela:     0x2716
//   FindWindow:       0xa47b90   thiscall(ecx=root, push id) -> ptr ou null
//   CreateWindow:     0xa39340   thiscall(ecx=root, push id) -> ptr
//   Setup(lo,hi):     0x9c07e0   thiscall(wnd, push hi, push lo)
//   luaIndex atual:   wnd+0xf8 (lo) / wnd+0xfc (hi)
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
typedef void* (__thiscall* CreateGameWindow_t)(void* root, int id);
typedef void (__thiscall* CloseGameWindow_t)(void* root, int id);
typedef int (__thiscall* SetupEnchantUI_t)(void* wnd, unsigned long lo, unsigned long hi);
typedef void (__thiscall* SetTopWindow_t)(void* root, void* wnd);

static const unsigned long K_UIROOT = 0x131f4e8;
static const int K_ENCHANT_WND_ID = 0x2716;
// root+0x4f0f4 = janela ativa/topo usada no roteamento de input; o
// fechamento (0xa2e770) zera o campo quando a janela fechada e a ativa
static void* const K_TOPWINDOW = (void*)(K_UIROOT + 0x4f0f4);

static FindWindowInRoot_t Game_FindWindow = (FindWindowInRoot_t)0x00a47b90;
static CreateGameWindow_t Game_CreateWindow = (CreateGameWindow_t)0x00a39340;
static CloseGameWindow_t Game_CloseWindow = (CloseGameWindow_t)0x00a2e770;
static SetupEnchantUI_t Game_SetupEnchantUI = (SetupEnchantUI_t)0x009c07e0;
static SetTopWindow_t Game_SetTopWindow = (SetTopWindow_t)0x00a4ba80;

// ---------------------------------------------------------------------------
// Estado
// ---------------------------------------------------------------------------
static HWND g_gameHwnd = nullptr;
static DWORD g_gameThreadId = 0;
static HWND g_overlay = nullptr;
static HWND g_combo = nullptr;
static HHOOK g_msgHook = nullptr;
static volatile long g_pendingFilter = -1; // -1 = nada; 0..16 = filtro
static bool g_tracking = false;
// luaIndex original do grupo (janela recem-aberta pelo servidor, lo < 1000000).
// Necessario porque, apos o primeiro filtro, wnd+0xf8 passa a guardar o
// luaIndex sintetico — "Sem filtro" precisa reabrir com o par original.
static volatile unsigned long g_origLo = 0;
static volatile unsigned long g_origHi = 0;
// Troca de filtro em 2 fases: o fechamento pela UI root (0xa2e770) e
// diferido — a janela so sai do registro depois que o jogo processa a
// fila. Recriar na mesma chamada pegava a janela em destruicao e a
// populacao ficava vazia. Fase 1 = fechou, aguardando sumir; fase 2 =
// sumiu, aguardando um tick para recriar e popular.
static volatile long g_phase = 0;
static volatile bool g_applying = false; // overlay nao pisca durante a troca
static unsigned long g_targetLo = 0, g_targetHi = 0;
static DWORD g_phaseTick = 0;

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

struct FilterDef { const wchar_t* name; unsigned long code; };
static const FilterDef g_filters[] = {
	{ L"Sem filtro (todos)",              0  },
	{ L"Status (Str/Agi/Vit/Int/Dex/Luk)",1  },
	{ L"Ataque",                          2  },
	{ L"Defesa",                          3  },
	{ L"Cast/Delay",                      4  },
	{ L"HP/SP",                           5  },
	{ L"Tamanho/Raca/Elemento",           6  },
	{ L"Espadachim",                      7  },
	{ L"Mercador",                        8  },
	{ L"Gatuno",                          9  },
	{ L"Arqueiro",                        10 },
	{ L"Mago",                            11 },
	{ L"Clerigo/Monge",                   12 },
	{ L"Taekwon/Solar",                   13 },
	{ L"Ninja/Kagerou",                   14 },
	{ L"Pistoleiro",                      15 },
	{ L"Invocador",                       16 },
};
static const int g_nFilters = sizeof(g_filters) / sizeof(g_filters[0]);

// ---------------------------------------------------------------------------
// Hook WH_GETMESSAGE: roda na thread do jogo quando ela bombeia mensagens.
// Executa acao pendente (troca de filtro) no contexto correto.
// ---------------------------------------------------------------------------
// ---------------------------------------------------------------------------
// Dump de campos da janela (diagnostico diferencial)
// ---------------------------------------------------------------------------
static void DumpWnd(const char* tag, void* wnd)
{
	if (!wnd) {
		ProxyLog("%s: wnd nulo", tag);
		return;
	}
	unsigned long* p = (unsigned long*)wnd;
	char line[1024];
	int n = wsprintfA(line, "%s:", tag);
	// offsets 0x04..0x110, so campos nao-zero
	for (int off = 4; off <= 0x110; off += 4) {
		unsigned long v = p[off / 4];
		if (v == 0) continue;
		int w = wsprintfA(line + n, " +%x=%X", off, v);
		if (n + w > 980) {
			ProxyLog("%s", line);
			n = 0;
			line[0] = '\0';
		}
		n += w;
	}
	if (n > 0)
		ProxyLog("%s", line);
}

static LRESULT CALLBACK GameMsgHook(int code, WPARAM wParam, LPARAM lParam)
{
	if (code >= 0) {
		void* wnd = Game_FindWindow((void*)K_UIROOT, K_ENCHANT_WND_ID);

		// captura o luaIndex original sempre que a janela esta limpa
		if (wnd && g_phase == 0) {
			unsigned long lo = *(unsigned long*)((char*)wnd + 0xf8);
			if (lo < 1000000ul && lo != g_origLo) {
				g_origLo = lo;
				g_origHi = *(unsigned long*)((char*)wnd + 0xfc);
				unsigned long container = *(unsigned long*)((char*)wnd + 0x100);
				int nItens = (int)(*(char**)((char*)wnd + 0xcc) - *(char**)((char*)wnd + 0xc8)) / 4;
				ProxyLog("captura orig lo=%lu hi=%lu container=%p armas=%d top=%p",
					lo, g_origHi, (void*)container, nItens, *(void**)K_TOPWINDOW);
				DumpWnd("natural", wnd);
			}
		}

		if (g_phase == 0 && g_pendingFilter >= 0) {
			long filtro = g_pendingFilter;
			g_pendingFilter = -1;
			unsigned long origLo = g_origLo;
			unsigned long origHi = g_origHi;
			if (!origLo && wnd) { // fallback: grupo atual da janela
				origLo = *(unsigned long*)((char*)wnd + 0xf8) % 1000000ul;
				origHi = *(unsigned long*)((char*)wnd + 0xfc);
				ProxyLog("fallback orig lo=%lu hi=%lu", origLo, origHi);
			}
			if (filtro == 0) {
				g_targetLo = origLo;
				g_targetHi = origHi;
			}
			else {
				g_targetLo = (unsigned long)filtro * 1000000ul + origLo % 1000000ul;
				g_targetHi = 0;
			}
			ProxyLog("filtro=%ld orig=(%lu,%lu) alvo=(%lu,%lu) wnd=%p",
				filtro, origLo, origHi, g_targetLo, g_targetHi, wnd);
			if (wnd && origLo) {
				g_phase = 1;
				g_phaseTick = GetTickCount();
				g_applying = true;
				Game_CloseWindow((void*)K_UIROOT, K_ENCHANT_WND_ID);
				ProxyLog("fechou (fase 1)");
			}
			else {
				ProxyLog("acao ignorada (wnd=%p origLo=%lu)", wnd, origLo);
			}
		}
		else if (g_phase == 1) {
			if (!wnd) {
				g_phase = 2;
				g_phaseTick = GetTickCount();
				ProxyLog("janela destruida (fase 2)");
			}
			else if (GetTickCount() - g_phaseTick > 3000) {
				// nao saiu do registro: reaproveita a janela existente
				g_phase = 2;
				g_phaseTick = GetTickCount();
				ProxyLog("timeout fase 1 — reaproveitando janela");
			}
		}
		else if (g_phase == 2 && GetTickCount() - g_phaseTick >= 600) {
			wnd = Game_FindWindow((void*)K_UIROOT, K_ENCHANT_WND_ID);
			if (!wnd)
				wnd = Game_CreateWindow((void*)K_UIROOT, K_ENCHANT_WND_ID);
			if (wnd) {
				Game_SetupEnchantUI(wnd, g_targetLo, g_targetHi);
				unsigned long container = *(unsigned long*)((char*)wnd + 0x100);
				int nItens = (int)(*(char**)((char*)wnd + 0xcc) - *(char**)((char*)wnd + 0xc8)) / 4;
				ProxyLog("Setup(%lu,%lu) wnd=%p container=%p armas=%d topAntes=%p",
					g_targetLo, g_targetHi, wnd, (void*)container, nItens, *(void**)K_TOPWINDOW);
				// restaura a janela recriada como janela ativa (input)
				Game_SetTopWindow((void*)K_UIROOT, wnd);
				ProxyLog("topDepois=%p (esperado %p)", *(void**)K_TOPWINDOW, wnd);
				DumpWnd("recriada", wnd);
				if (!Game_FindWindow((void*)K_UIROOT, K_ENCHANT_WND_ID))
					ProxyLog("janela sumiu apos Setup (container ausente?)");
			}
			else {
				ProxyLog("falha ao recriar janela");
			}
			g_phase = 0;
			g_applying = false;
		}
	}
	return CallNextHookEx(g_msgHook, code, wParam, lParam);
}

// ---------------------------------------------------------------------------
// Overlay: windowWS_POPUP com ComboBox
// ---------------------------------------------------------------------------
static LRESULT CALLBACK OverlayProc(HWND hwnd, UINT msg, WPARAM wParam, LPARAM lParam)
{
	switch (msg) {
	case WM_COMMAND:
		if (HIWORD(wParam) == CBN_SELCHANGE && (HWND)lParam == g_combo) {
			int sel = (int)SendMessage(g_combo, CB_GETCURSEL, 0, 0);
			if (sel >= 0 && sel < g_nFilters)
				InterlockedExchange(&g_pendingFilter, (long)g_filters[sel].code);
		}
		return 0;
	case WM_DESTROY:
		g_combo = nullptr;
		g_overlay = nullptr;
		return 0;
	}
	return DefWindowProcW(hwnd, msg, wParam, lParam);
}

static void CreateOverlay()
{
	if (g_overlay) return;
	WNDCLASSEXW wc = { sizeof(wc) };
	wc.lpfnWndProc = OverlayProc;
	wc.hInstance = GetModuleHandleW(nullptr);
	wc.lpszClassName = L"VibeEnchantFilter";
	wc.hCursor = LoadCursor(nullptr, IDC_ARROW);
	RegisterClassExW(&wc);

	RECT rc;
	GetClientRect(g_gameHwnd, &rc);
	POINT pt = { rc.right * 55 / 100, rc.top + rc.bottom * 22 / 100 };
	ClientToScreen(g_gameHwnd, &pt);

	g_overlay = CreateWindowExW(
		WS_EX_TOPMOST | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE,
		L"VibeEnchantFilter", L"", WS_POPUP,
		pt.x, pt.y, 230, 200,
		nullptr, nullptr, wc.hInstance, nullptr);
	if (!g_overlay) return;

	g_combo = CreateWindowExW(
		0, L"COMBOBOX", L"",
		WS_CHILD | WS_VISIBLE | CBS_DROPDOWNLIST | WS_VSCROLL,
		2, 2, 224, 200,
		g_overlay, nullptr, wc.hInstance, nullptr);
	HFONT font = CreateFontW(-14, 0, 0, 0, FW_NORMAL, 0, 0, 0, DEFAULT_CHARSET,
		OUT_DEFAULT_PRECIS, CLIP_DEFAULT_PRECIS, CLEARTYPE_QUALITY,
		DEFAULT_PITCH, L"Segoe UI");
	SendMessage(g_combo, WM_SETFONT, (WPARAM)font, TRUE);
	for (int i = 0; i < g_nFilters; i++)
		SendMessageW(g_combo, CB_ADDSTRING, 0, (LPARAM)g_filters[i].name);
	SendMessage(g_combo, CB_SETCURSEL, 0, 0);
	ShowWindow(g_overlay, SW_SHOWNOACTIVATE);
}

static void UpdateOverlay()
{
	void* wnd = Game_FindWindow((void*)K_UIROOT, K_ENCHANT_WND_ID);
	if (g_applying) {
		// janela em recriacao: manter o overlay como esta
	}
	else if (wnd && !g_tracking) {
		g_tracking = true;
		CreateOverlay();
	}
	else if (!wnd && g_tracking) {
		g_tracking = false;
		if (g_overlay) { DestroyWindow(g_overlay); g_overlay = nullptr; g_combo = nullptr; }
	}
	if (wnd && g_overlay) {
		// reposiciona acompanhando a janela do jogo
		RECT rc;
		GetClientRect(g_gameHwnd, &rc);
		POINT pt = { rc.right * 55 / 100, rc.top + rc.bottom * 22 / 100 };
		ClientToScreen(g_gameHwnd, &pt);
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
