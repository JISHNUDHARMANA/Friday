import os
import subprocess
import platform

# Common app name aliases mapped to their executable/shortcut commands on Windows
aliases = {
    "chrome": "chrome",
    "google chrome": "chrome",
    "vscode": "code",
    "vs code": "code",
    "notepad": "notepad",
    "calculator": "calc",
    "spotify": "spotify",
    "explorer": "explorer",
    "word": "winword",
    "excel": "excel",
    "powerpoint": "powerpnt"
}

def open_application(app_name):
    app_name = app_name.lower().strip()
    cmd = aliases.get(app_name, app_name)
    try:
        # start "" "command" is the correct way to use start on Windows with quotes/spaces
        subprocess.Popen(f'start "" "{cmd}"', shell=True)
        return f"Opening {app_name}, sir."
    except Exception as e:
        print(f"[Open App Error] {e}")
        return f"I couldn't open {app_name}. Please make sure it is installed."

def shutdown():
    os.system("shutdown /s /t 5")
    return "Initiating system shutdown in 5 seconds."

def restart():
    os.system("shutdown /r /t 5")
    return "Initiating system restart in 5 seconds."

def sleep():
    os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
    return "Putting the system to sleep."

def get_system_status():
    """Retrieve actual CPU and RAM utilization metrics."""
    try:
        import psutil
        cpu = psutil.cpu_percent(interval=0.1)
        mem = psutil.virtual_memory()
        return f"Boss, the CPU usage is currently at {cpu} percent, and memory utilization is at {mem.percent} percent."
    except ImportError:
        return "I can't read system diagnostics right now because the psutil library is not loaded."
    except Exception as e:
        return f"Error retrieving system diagnostics: {e}"

def _get_volume_control():
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    from comtypes import CLSCTX_ALL
    import ctypes
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = ctypes.cast(interface, ctypes.POINTER(IAudioEndpointVolume))
    return volume

def set_volume(level):
    try:
        volume = _get_volume_control()
        volume.SetMasterVolumeLevelScalar(level / 100, None)
        return f"Volume set to {level} percent, Boss."
    except Exception as e:
        return f"Failed to adjust volume: {e}"

def increase_volume():
    try:
        volume = _get_volume_control()
        current = volume.GetMasterVolumeLevelScalar()
        new = min(1.0, current + 0.1)
        volume.SetMasterVolumeLevelScalar(new, None)
        return "Volume increased by 10 percent."
    except Exception as e:
        return f"Failed to increase volume: {e}"

def decrease_volume():
    try:
        volume = _get_volume_control()
        current = volume.GetMasterVolumeLevelScalar()
        new = max(0.0, current - 0.1)
        volume.SetMasterVolumeLevelScalar(new, None)
        return "Volume decreased by 10 percent."
    except Exception as e:
        return f"Failed to decrease volume: {e}"

def mute():
    try:
        volume = _get_volume_control()
        volume.SetMute(1, None)
        return "System muted."
    except Exception as e:
        return f"Failed to mute: {e}"

def unmute():
    try:
        volume = _get_volume_control()
        volume.SetMute(0, None)
        return "System unmuted."
    except Exception as e:
        return f"Failed to unmute: {e}"
