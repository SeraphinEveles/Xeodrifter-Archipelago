"""Minimal Win32 process access for a 32-bit game, using only ctypes."""
from __future__ import annotations

import ctypes
import sys
from functools import lru_cache

PROCESS_ACCESS = 0x0008 | 0x0010 | 0x0020 | 0x0400 | 0x00100000  # VM_OPERATION | READ | WRITE | QUERY | SYNCHRONIZE
MEM_COMMIT_RESERVE = 0x3000
PAGE_EXECUTE_READWRITE = 0x40
TH32CS_SNAPPROCESS = 0x2
TH32CS_SNAPMODULES = 0x8 | 0x10
INVALID_HANDLE = ctypes.c_void_p(-1).value


class ProcessGone(Exception):
    """The game closed, or its memory cannot be reached."""


class ProcessMemory:
    """Read and write another process' memory. Addresses are absolute."""

    def __init__(self, handle: int, base: int):
        self.handle = handle
        self.base = base

    @staticmethod
    @lru_cache(maxsize=None)
    def _k32():
        from ctypes import wintypes as w
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.OpenProcess.restype = w.HANDLE
        k.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
        k.CloseHandle.argtypes = [w.HANDLE]
        k.CreateToolhelp32Snapshot.restype = w.HANDLE
        k.CreateToolhelp32Snapshot.argtypes = [w.DWORD, w.DWORD]
        k.WaitForSingleObject.restype = w.DWORD
        k.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
        size_p = ctypes.POINTER(ctypes.c_size_t)
        k.ReadProcessMemory.argtypes = [w.HANDLE, w.LPCVOID, w.LPVOID, ctypes.c_size_t, size_p]
        k.WriteProcessMemory.argtypes = [w.HANDLE, w.LPVOID, w.LPCVOID, ctypes.c_size_t, size_p]
        k.VirtualAllocEx.restype = w.LPVOID
        k.VirtualAllocEx.argtypes = [w.HANDLE, w.LPVOID, ctypes.c_size_t, w.DWORD, w.DWORD]
        k.VirtualProtectEx.argtypes = [w.HANDLE, w.LPVOID, ctypes.c_size_t, w.DWORD, ctypes.POINTER(w.DWORD)]
        k.FlushInstructionCache.argtypes = [w.HANDLE, w.LPCVOID, ctypes.c_size_t]
        return k

    @classmethod
    def attach(cls, exe_name: str) -> "ProcessMemory | None":
        """Find a running process by exe name. Returns None when it is not running."""
        if sys.platform != "win32":
            raise OSError("The Xeodrifter client needs Windows.")
        from ctypes import wintypes as w

        class PROCESSENTRY32W(ctypes.Structure):
            _fields_ = [("dwSize", w.DWORD), ("cntUsage", w.DWORD), ("th32ProcessID", w.DWORD),
                        ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", w.DWORD),
                        ("cntThreads", w.DWORD), ("th32ParentProcessID", w.DWORD),
                        ("pcPriClassBase", w.LONG), ("dwFlags", w.DWORD), ("szExeFile", w.WCHAR * 260)]

        class MODULEENTRY32W(ctypes.Structure):
            _fields_ = [("dwSize", w.DWORD), ("th32ModuleID", w.DWORD), ("th32ProcessID", w.DWORD),
                        ("GlblcntUsage", w.DWORD), ("ProccntUsage", w.DWORD),
                        ("modBaseAddr", ctypes.c_void_p), ("modBaseSize", w.DWORD),
                        ("hModule", w.HMODULE), ("szModule", w.WCHAR * 256), ("szExePath", w.WCHAR * 260)]

        k = cls._k32()
        for call in (k.Process32FirstW, k.Process32NextW, k.Module32FirstW, k.Module32NextW):
            call.argtypes = [w.HANDLE, ctypes.c_void_p]

        def walk(flags, pid, entry, first, following):
            snap = k.CreateToolhelp32Snapshot(flags, pid)
            if not snap or snap == INVALID_HANDLE:
                return
            try:
                entry.dwSize = ctypes.sizeof(entry)
                ok = first(snap, ctypes.byref(entry))
                while ok:
                    yield entry
                    ok = following(snap, ctypes.byref(entry))
            finally:
                k.CloseHandle(snap)

        pid = next((e.th32ProcessID for e in walk(TH32CS_SNAPPROCESS, 0, PROCESSENTRY32W(),
                                                  k.Process32FirstW, k.Process32NextW)
                    if e.szExeFile.lower() == exe_name.lower()), None)
        if pid is None:
            return None
        base = next((e.modBaseAddr for e in walk(TH32CS_SNAPMODULES, pid, MODULEENTRY32W(),
                                                 k.Module32FirstW, k.Module32NextW)
                     if e.szModule.lower() == exe_name.lower()), None)
        if not base:
            return None  # still starting up
        handle = k.OpenProcess(PROCESS_ACCESS, False, pid)
        if not handle:
            raise PermissionError("Windows refused access to Xeodrifter. If the game runs as administrator, "
                                  "start the Archipelago client as administrator too.")
        return cls(handle, base)

    def alive(self) -> bool:
        return self._k32().WaitForSingleObject(self.handle, 0) == 0x102  # WAIT_TIMEOUT: still running

    def close(self) -> None:
        if self.handle:
            self._k32().CloseHandle(self.handle)
            self.handle = 0

    def read(self, address: int, size: int) -> bytes:
        buf, done = ctypes.create_string_buffer(size), ctypes.c_size_t()
        if not self._k32().ReadProcessMemory(self.handle, address, buf, size, ctypes.byref(done)) or done.value != size:
            raise ProcessGone(f"read failed at {address:#x}")
        return buf.raw

    def write(self, address: int, data: bytes) -> None:
        done = ctypes.c_size_t()
        if not self._k32().WriteProcessMemory(self.handle, address, data, len(data), ctypes.byref(done)) \
                or done.value != len(data):
            raise ProcessGone(f"write failed at {address:#x}")

    def write_code(self, address: int, data: bytes) -> None:
        from ctypes import wintypes as w
        k, old = self._k32(), w.DWORD()
        if not k.VirtualProtectEx(self.handle, address, len(data), PAGE_EXECUTE_READWRITE, ctypes.byref(old)):
            raise ProcessGone(f"cannot unlock code at {address:#x}")
        try:
            self.write(address, data)
        finally:
            k.VirtualProtectEx(self.handle, address, len(data), old.value, ctypes.byref(old))
            k.FlushInstructionCache(self.handle, address, len(data))

    def allocate(self, size: int) -> int:
        address = self._k32().VirtualAllocEx(self.handle, None, size, MEM_COMMIT_RESERVE, PAGE_EXECUTE_READWRITE)
        if not address:
            raise ProcessGone("could not reserve memory in the game")
        return address
