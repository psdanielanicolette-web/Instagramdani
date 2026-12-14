#!/usr/bin/env bash
# Instala el motor de voz en off con la voz clonada de Daniela.
#   · Chatterbox Multilingual (Resemble AI, licencia MIT): clona la voz con una
#     muestra de 10-20 s y habla español. Corre en CPU, sin cuentas ni pagos.
#   · faster-whisper: transcribe cada toma para verificar que dijo bien la frase
#     y para cortar las grabaciones reales frase por frase.
# Queda en ~/.venv-voz (fuera del repo). Es idempotente: si ya está, no hace nada.
# Uso: bash tools/voz/instalar_voz.sh
set -euo pipefail
VENV="${VOZ_VENV:-$HOME/.venv-voz}"
PY="$VENV/bin/python"
CPU="https://download.pytorch.org/whl/cpu"

if [ -x "$PY" ] && "$PY" -c "import chatterbox.mtl_tts, faster_whisper, pyloudnorm" 2>/dev/null; then
  echo "✓ motor de voz ya instalado en $VENV"
  exit 0
fi

command -v ffmpeg >/dev/null || { echo "✗ falta ffmpeg"; exit 1; }
python3 -m venv "$VENV"
"$VENV/bin/pip" install -q --upgrade pip
# torch de CPU primero (si no, pip baja la versión con CUDA: varios GB)
"$VENV/bin/pip" install -q "torch==2.6.0" "torchaudio==2.6.0" --index-url "$CPU"
"$VENV/bin/pip" install -q chatterbox-tts faster-whisper pyloudnorm soundfile --extra-index-url "$CPU"
# chatterbox arrastra librerías de CUDA que en CPU no sirven
NV=$("$VENV/bin/pip" list 2>/dev/null | awk '/^nvidia-/{print $1}')
[ -n "$NV" ] && "$VENV/bin/pip" uninstall -y -q $NV || true

echo "· descargando modelos (la primera vez, ≈3 GB)…"
"$PY" - <<'EOF'
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
ChatterboxMultilingualTTS.from_pretrained(device="cpu")
WhisperModel("small", device="cpu", compute_type="int8")
print("✓ modelos listos")
EOF
echo "✓ motor de voz instalado en $VENV"
