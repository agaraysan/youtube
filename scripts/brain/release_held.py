# brain/hold の画像つき台本のうち、絵が全部そろったものを brain/episodes・brain/shorts へ移す。使い方: release_held.py [--go]
import json,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[2]; H=R/'brain/hold'
def have(p): 
    d=R/p; return d.is_dir() and any(x.suffix.lower() in ('.png','.jpg','.jpeg','.webp') for x in d.iterdir())
for f in sorted(H.glob('brain_*.json')):
    ep=json.loads(f.read_text()); imgs={s['image'] for s in ep['scenes'] if s.get('image')}
    miss=[i for i in imgs if not have(i)]
    print(f.stem, 'ready' if not miss else f'missing {len(miss)}')
    if not miss and '--go' in sys.argv:
        f.rename(R/'brain/episodes'/f.name)
        for s in H.glob(f'shorts/{f.stem}_q*.json'): s.rename(R/'brain/shorts'/s.name)
