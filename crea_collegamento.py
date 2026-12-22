# Crea il collegamento "Ugo DJ" sul Desktop. Cerca il Desktop anche se e' su OneDrive.
import os, subprocess
qui = os.path.dirname(os.path.abspath(__file__))
target = os.path.join(qui, "UgoDJ.py")

def desktop():
    cand = []
    one = os.environ.get("OneDrive") or os.environ.get("OneDriveConsumer")
    if one:
        cand.append(os.path.join(one, "Desktop"))
    cand.append(os.path.join(os.path.expanduser("~"), "Desktop"))
    cand.append(os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop"))
    for d in cand:
        if os.path.isdir(d):
            return d
    return cand[-1]

lnk = os.path.join(desktop(), "Ugo DJ.lnk")
ps = (
    "$s=(New-Object -ComObject WScript.Shell).CreateShortcut(%r);"
    "$s.TargetPath='pyw';"
    "$s.Arguments='-3.12 \"%s\"';"
    "$s.WorkingDirectory=%r;"
    "$s.IconLocation='shell32.dll,138';"
    "$s.Save()"
) % (lnk, target, qui)
try:
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    print("Collegamento creato:", lnk)
except Exception as e:
    print("Non sono riuscito a creare l'icona sul Desktop:", e)
    print("Puoi sempre avviare Ugo con 'AVVIA UGO DJ.bat' dentro la cartella.")
