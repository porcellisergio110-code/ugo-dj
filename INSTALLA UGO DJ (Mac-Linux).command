#!/bin/bash
cd "$(dirname "$0")"
echo "=== Installo Ugo DJ (Mac/Linux) - una volta sola ==="
if ! command -v python3 >/dev/null 2>&1; then
  echo "Manca Python 3. Su Mac: installa da https://www.python.org/downloads/"
  echo "Su Linux: sudo apt install python3 python3-tk python3-pip"
  read -p "Premi Invio per chiudere..."; exit 1
fi
python3 -c "import tkinter" 2>/dev/null || echo "NOTA: su Linux potrebbe servire:  sudo apt install python3-tk"
echo "Scarico i programmi per l'audio (serve internet solo adesso)..."
python3 -m pip install --user --quiet --upgrade imageio-ffmpeg pygame edge-tts
echo "FATTO! Avvia con 'AVVIA UGO DJ (Mac-Linux).command'."
read -p "Premi Invio per chiudere..."
