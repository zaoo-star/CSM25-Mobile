/*
 * csm_helper.exe - runs inside Wine next to Czech Soccer Manager.
 *
 * 1. Reads C:\csm_helper.cfg: line 1 = game exe (Windows path), line 2 = arguments.
 * 2. Starts the game in its own folder.
 * 3. While the game runs, checks every 150 ms whether the foreground window has a text caret
 *    (the player tapped into a text/number field) and writes "1 <field id>" or "0 0" to C:\csm_ime.txt
 *    whenever that changes (also when the caret moves to another field). The Android app reads the file and shows or hides its number keyboard.
 * 4. Exits with the game's exit code, so the Wine session ends when the game is closed.
 *    The exit code is also written to C:\csm_exit.txt, so the app knows when an installer has really finished.
 *
 * Build: i686-w64-mingw32-gcc -O2 -s -mwindows -o csm_helper.exe csm_helper.c
 */
#include <windows.h>
#include <stdio.h>
#include <string.h>

static void write_state(int state, HWND field) {
    char tmp[] = "C:\\csm_ime.tmp", dst[] = "C:\\csm_ime.txt";
    FILE *f = fopen(tmp, "wb");
    if (!f) return;
    fprintf(f, "%d %lu\n", state, (unsigned long)(ULONG_PTR)field);
    fclose(f);
    MoveFileExA(tmp, dst, MOVEFILE_REPLACE_EXISTING);
}

static int finish(int code) {
    FILE *f = fopen("C:\\csm_exit.tmp", "wb");
    if (f) { fprintf(f, "%d\n", code); fclose(f); MoveFileExA("C:\\csm_exit.tmp", "C:\\csm_exit.txt", MOVEFILE_REPLACE_EXISTING); }
    return code;
}

static void trim(char *s) {
    size_t n = strlen(s);
    while (n && (s[n - 1] == '\r' || s[n - 1] == '\n' || s[n - 1] == ' ')) s[--n] = 0;
}

int WINAPI WinMain(HINSTANCE inst, HINSTANCE prev, LPSTR cmdline, int show) {
    char exe[MAX_PATH] = "", args[1024] = "", dir[MAX_PATH], line[2 * MAX_PATH + 1100];
    FILE *cfg = fopen("C:\\csm_helper.cfg", "rb");
    if (!cfg) return finish(2);
    if (!fgets(exe, sizeof exe, cfg)) { fclose(cfg); return finish(3); }
    if (!fgets(args, sizeof args, cfg)) args[0] = 0;
    fclose(cfg);
    trim(exe); trim(args);
    if (!exe[0]) return finish(3);

    strcpy(dir, exe);
    char *slash = strrchr(dir, '\\');
    if (slash) *slash = 0;
    snprintf(line, sizeof line, "\"%s\"%s%s", exe, args[0] ? " " : "", args);

    STARTUPINFOA si; PROCESS_INFORMATION pi;
    ZeroMemory(&si, sizeof si); si.cb = sizeof si;
    ZeroMemory(&pi, sizeof pi);
    write_state(0, NULL);
    if (!CreateProcessA(NULL, line, NULL, NULL, FALSE, 0, NULL, slash ? dir : NULL, &si, &pi)) return finish(4);

    HWND last = NULL;
    for (;;) {
        if (WaitForSingleObject(pi.hProcess, 150) == WAIT_OBJECT_0) break;
        GUITHREADINFO gi;
        ZeroMemory(&gi, sizeof gi); gi.cbSize = sizeof gi;
        HWND field = NULL;
        if (GetGUIThreadInfo(0, &gi) && gi.hwndCaret && IsWindowVisible(gi.hwndCaret)) {
            DWORD pid = 0;
            GetWindowThreadProcessId(gi.hwndCaret, &pid);
            if (pid == pi.dwProcessId) field = gi.hwndCaret;
        }
        if (field != last) { write_state(field != NULL, field); last = field; }
    }
    write_state(0, NULL);
    DWORD code = 0;
    GetExitCodeProcess(pi.hProcess, &code);
    CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
    return finish((int)code);
}
