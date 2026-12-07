#!/usr/bin/env python3
"""Собирает «Новогодний» в .zpk (без zeus) и QR установки.
Запуск из корня репо:  python3 novogodniy/src/build.py   (картинки — gen_assets.py, проверка — node novogodniy/tests/sim.js)"""
import json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(HERE); REPO = os.path.dirname(K)
FACE = dict(appid=1137160, ru='Новогодний', en='New Year', ver='1.0.0', code=1,
            desc='Новогодний — гирлянда, новогодние иконки каждые 5 секунд, 9 видов стрелок по касанию центра')


def qr(url, path):
    import qrcode
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=2)
    q.add_data(url); q.make(fit=True); q.make_image(fill_color='black', back_color='white').save(path)


def build():
    names = json.load(open(f'{K}/build/names.json', encoding='utf-8'))
    tmp = tempfile.mkdtemp(); os.makedirs(f'{tmp}/device/watchface')
    shutil.copy(f'{REPO}/winter/src/app.js', f'{tmp}/device/app.js')
    body = (f"const HANDS = {json.dumps(names['hands'])};\n"
            f"const HAND_NAMES = {json.dumps(names['hand_names'], ensure_ascii=False)};\n"
            f"const ICONS = {json.dumps(names['icons'])};\nconst FRAMES = {names['frames']};\n"
            "const STATE_FILE = 'novogodniy_state.txt';\n" + open(f'{HERE}/index.js', encoding='utf-8').read())
    assert body.count('WatchFace({') == 1
    body = body.replace('WatchFace({', '__$$module$$__.module = DeviceRuntimeCore.WatchFace({')
    js = ("try {\n    (() => {\n        const __$$app$$__ = __$$hmAppManager$$__.currentApp;\n"
          "        const __$$module$$__ = __$$app$$__.current;\n"
          "        const h = new DeviceRuntimeCore.WidgetFactory(new DeviceRuntimeCore.HmDomApi(__$$app$$__, __$$module$$__));\n"
          + body + "\n    })();\n} catch (e) { console.log('Mini Program Error', e); }\n")
    open(f'{tmp}/device/watchface/index.js', 'w', encoding='utf-8').write(js)
    open(f'{K}/build/index.js', 'w', encoding='utf-8').write(js)
    small = f'{K}/build/assets_small'; shutil.rmtree(small, ignore_errors=True); os.makedirs(small)
    import imagequant
    from PIL import Image
    for f in sorted(os.listdir(f'{K}/assets')):
        im = Image.open(f'{K}/assets/{f}')
        if f in ('bg.png', 'preview.png'):
            im.convert('RGB').save(f'{small}/{f}', optimize=True)
        else:
            imagequant.quantize_pil_image(im.convert('RGBA'), dithering_level=1.0, max_colors=256).save(f'{small}/{f}', optimize=True)
    out = f'{K}/novogodniy-{FACE["ver"]}.zpk'
    env = dict(os.environ, MF_APPID=str(FACE['appid']), MF_NAME_RU=FACE['ru'], MF_NAME_EN=FACE['en'],
               MF_VCODE=str(FACE['code']), MF_VNAME=FACE['ver'], MF_DESC=FACE['desc'])
    subprocess.check_call([sys.executable, f'{REPO}/winter/src/pack_zpk.py', tmp, small, out], env=env)
    shutil.copy(out, f'{K}/server/files/novogodniy.zpk')
    shutil.rmtree(tmp)
    for host, suf in (('pay.softosale.ru', ''), ('softosale.sulfuroren.workers.dev', '-intl')):
        qr(f'zpkd1://{host}/novogodniy/files/novogodniy.zpk', f'{K}/server/install-qr{suf}.png')


if __name__ == '__main__':
    build()
