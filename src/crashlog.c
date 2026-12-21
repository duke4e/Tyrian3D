/*
 * Tyrian3D developer tooling: where the game crashed. With TYR3D_LOG_CRASH set, a crash prints its calls (functions,
 * files and lines from the build's .pdb) to the log and the process ends with the exception's code, so tools that run
 * the game (tools/pacing.py) say it crashed and where. Windows only. A file of its own: windows.h and the game's names
 * don't go together.
 */
#include "crashlog.h"

#ifdef _WIN32

#include <windows.h>
#include <dbghelp.h>
#include <stdio.h>
#include <stdlib.h>

#pragma comment(lib, "dbghelp.lib")

static LONG WINAPI crashed(EXCEPTION_POINTERS *info)
{
	const HANDLE process = GetCurrentProcess();
	fprintf(stderr, "crash: exception %08lx at %p\n", info->ExceptionRecord->ExceptionCode, info->ExceptionRecord->ExceptionAddress);
	SymSetOptions(SYMOPT_LOAD_LINES | SYMOPT_UNDNAME);
	SymInitialize(process, NULL, TRUE);
	CONTEXT context = *info->ContextRecord;
	STACKFRAME64 frame = { 0 };
	frame.AddrPC.Offset = context.Rip;
	frame.AddrFrame.Offset = context.Rbp;
	frame.AddrStack.Offset = context.Rsp;
	frame.AddrPC.Mode = frame.AddrFrame.Mode = frame.AddrStack.Mode = AddrModeFlat;
	for (int i = 0; i < 16; ++i)
	{
		if (!StackWalk64(IMAGE_FILE_MACHINE_AMD64, process, GetCurrentThread(), &frame, &context, NULL,
		                 SymFunctionTableAccess64, SymGetModuleBase64, NULL) || frame.AddrPC.Offset == 0)
			break;
		char room[sizeof(SYMBOL_INFO) + 256] = { 0 };
		SYMBOL_INFO *symbol = (SYMBOL_INFO *)room;
		symbol->SizeOfStruct = sizeof(SYMBOL_INFO);
		symbol->MaxNameLen = 255;
		DWORD64 off = 0;
		DWORD column = 0;
		IMAGEHLP_LINE64 line = { sizeof(line) };
		// (a caller's address is the one after its call: the line before it)
		const DWORD64 at = frame.AddrPC.Offset - (i > 0 ? 1 : 0);
		const BOOL named = SymFromAddr(process, at, &off, symbol), lined = SymGetLineFromAddr64(process, at, &column, &line);
		fprintf(stderr, "crash: %s %s:%lu\n", named ? symbol->Name : "?", lined ? line.FileName : "?", lined ? line.LineNumber : 0);
	}
	fflush(stdout);
	fflush(stderr);
	return EXCEPTION_EXECUTE_HANDLER;
}

void crashlog_init(void)
{
	if (getenv("TYR3D_LOG_CRASH") != NULL)
		SetUnhandledExceptionFilter(crashed);
}

#else

void crashlog_init(void)
{
}

#endif
