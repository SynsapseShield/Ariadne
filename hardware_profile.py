"""Private machine facts and on-demand aggregate resources, not a monitor."""
import ctypes, json, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent
PROFILE = ROOT / "workspace" / "hardware-profile.json"
GIB = 2**30
ALLOWED = ("cpu","physical_cores","logical_threads","ram_gib","gpu","vram_gib","os","workspace_disk_gib","verified_at","verification")
GUIDANCE = (
    "Private workstation context, never publish or include in public drafts. "
    "Protect responsiveness and stability. Use a small, bounded local model, one workload at a time, with short passes and rest periods. "
    "Prefer a verified CPU-only configuration if GPU offload cannot be bounded. "
    "Do not run stress tests, download or switch to a larger model automatically, or restart failed inference automatically. "
    "Stop promptly on unexpected resource pressure or instability; save completed work. "
    "This is guidance, not an enforced resource limit. Confirm actual runtime controls and stopping behavior before unattended work."
)

def snapshot():
    try:
        raw = json.loads(PROFILE.read_text(encoding="utf-8"))
        facts = {key: raw[key] for key in ALLOWED if key in raw}
    except (OSError, ValueError, TypeError, KeyError):
        facts = {}
    # No processes, files, user activity or network inventory. Only the totals needed by this pass.
    facts["available_ram_gib_now"] = None
    if sys.platform == "win32":
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [("dwLength",ctypes.c_ulong),("dwMemoryLoad",ctypes.c_ulong)] + [
                (key,ctypes.c_ulonglong) for key in ("ullTotalPhys","ullAvailPhys","ullTotalPageFile",
                "ullAvailPageFile","ullTotalVirtual","ullAvailVirtual","ullAvailExtendedVirtual")]
        try:
            status=MEMORYSTATUSEX()
            status.dwLength=ctypes.sizeof(status)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                facts["available_ram_gib_now"]=round(status.ullAvailPhys/GIB,1)
        except (AttributeError,OSError,ValueError):
            pass
    try:
        facts["workspace_free_gib_now"]=round(shutil.disk_usage(ROOT).free/GIB,1)
    except OSError:
        facts["workspace_free_gib_now"]=None
    return facts

def private_context():
    return GUIDANCE+"\n"+json.dumps(snapshot(),ensure_ascii=True,sort_keys=True)
