# -*- coding: utf-8 -*-
"""Baixa o modelo LaMa em ONNX (licença Apache-2.0, huggingface.co/Carve/LaMa-ONNX) para
videos/modelos_lama/lama_fp32.onnx e confere o SHA-256. Usado para limpar fundos (imagens/scripts/g_ui.py)
e no vídeo do Yoshino (videos/ys00/limpa.py).
uso: python ferramentas/baixa_lama.py
"""
import hashlib, os, sys, urllib.request
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = 'https://huggingface.co/Carve/LaMa-ONNX/resolve/main/lama_fp32.onnx'
SHA256 = '1faef5301d78db7dda502fe59966957ec4b79dd64e16f03ed96913c7a4eb68d6'
d = os.path.join(RAIZ, 'videos', 'modelos_lama', 'lama_fp32.onnx'); os.makedirs(os.path.dirname(d), exist_ok=True)
if not os.path.exists(d):
    print('baixando', URL); urllib.request.urlretrieve(URL, d + '.parcial'); os.replace(d + '.parcial', d)
h = hashlib.sha256(open(d, 'rb').read()).hexdigest()
print('ok' if h == SHA256 else 'NÃO CONFERE: ' + h); sys.exit(0 if h == SHA256 else 1)
