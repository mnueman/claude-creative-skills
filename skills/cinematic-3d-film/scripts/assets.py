# python assets.py NAME[:RES] ... : free CC0 models and textures from Poly Haven into assets/NAME/
import json, os, sys, urllib.request as U
def get(u): return U.urlopen(U.Request(u, headers={'User-Agent': 'blender-film/1.0'}), timeout=60).read()
def save(u, p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p + '.tmp', 'wb').write(get(u)); os.replace(p + '.tmp', p)
for a in sys.argv[1:]:
    name, res = (a.split(':') + ['2k'])[:2]; f, kind = (json.loads(get(f'https://api.polyhaven.com/{q}/{name}')) for q in ('files', 'info')); kind = kind['type']; d = f'assets/{name}'
    if kind == 2:                                                       # a model
        g = f['gltf'][res]['gltf']; save(g['url'], f'{d}/model.gltf')
        for p, v in g['include'].items():
            if '..' not in p: save(v['url'], f'{d}/{p}')
        if 'Alpha' in f: save(f['Alpha'][res]['png']['url'], f'{d}/alpha.png')   # leaf shapes. The model file leaves them out, and without them a bush is a pile of cards
    elif kind == 0: save(f['hdri'][res]['hdr']['url'], f'{d}/sky.hdr')
    else:                                                               # a surface: color, roughness, bumps
        for key, out in (('Diffuse', 'color'), ('Rough', 'rough'), ('nor_gl', 'normal')): save(f[key][res]['jpg']['url'], f'{d}/{out}.jpg')
    print(name, 'ok', flush=True)
