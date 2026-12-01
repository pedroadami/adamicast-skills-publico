"""Baixa os modelos ONNX de rosto usados por analyze_framing.py para ../assets/modelos/.

python baixar_modelos.py

YuNet (deteccao de rosto) e SFace (identidade) vem do OpenCV Zoo. O WeSpeaker (voz) nao e baixado aqui:
coloque wespeaker_en_voxceleb_resnet34.onnx em assets/modelos/ manualmente (veja o README da raiz).
"""
import sys
import urllib.request
from pathlib import Path

ZOO = 'https://github.com/opencv/opencv_zoo/raw/main/models'
MODELOS = {
    'face_detection_yunet_2023mar.onnx': f'{ZOO}/face_detection_yunet/face_detection_yunet_2023mar.onnx',
    'face_recognition_sface_2021dec.onnx': f'{ZOO}/face_recognition_sface/face_recognition_sface_2021dec.onnx',
}
DEST = Path(__file__).resolve().parent.parent / 'assets/modelos'

DEST.mkdir(parents=True, exist_ok=True)
for nome, url in MODELOS.items():
    alvo = DEST / nome
    if alvo.exists() and alvo.stat().st_size > 100_000:
        print(f'ja existe: {nome}')
        continue
    print(f'baixando {nome} ...')
    try:
        tmp = alvo.with_suffix('.part')
        urllib.request.urlretrieve(url, tmp)
        tmp.replace(alvo)
    except Exception as e:
        sys.exit(f'FAIL: {nome}: {e}')
    print(f'ok: {alvo} ({alvo.stat().st_size} bytes)')
if not (DEST / 'wespeaker_en_voxceleb_resnet34.onnx').exists():
    print('AVISO: falta wespeaker_en_voxceleb_resnet34.onnx (passo manual, veja o README).')
