"""audio/src/*.txt -> audio/*.mp3 (az-AZ-BanuNeural) + audio/index.json.
Each .txt: first line = title, rest = text. MP3 is rebuilt only when text changes."""
import asyncio, glob, hashlib, json, os
import edge_tts
VOICE = 'az-AZ-BanuNeural'
D = os.path.dirname(os.path.abspath(__file__))
idx_path = os.path.join(D, 'index.json')
old = {}
if os.path.exists(idx_path):
    old = {x['id']: x for x in json.load(open(idx_path, encoding='utf-8'))}
async def main():
    out = []
    for f in sorted(glob.glob(os.path.join(D, 'src', '*.txt'))):
        sid = os.path.splitext(os.path.basename(f))[0]
        raw = open(f, encoding='utf-8').read().strip()
        title, _, body = raw.partition('\n')
        h = hashlib.sha1((VOICE + raw).encode()).hexdigest()[:12]
        mp3 = os.path.join(D, sid + '.mp3')
        if not (os.path.exists(mp3) and old.get(sid, {}).get('h') == h):
            print('TTS', sid)
            await edge_tts.Communicate(body.strip(), VOICE).save(mp3)
        out.append({'id': sid, 'title': title.strip(), 'file': sid + '.mp3', 'h': h,
                    'kb': os.path.getsize(mp3) // 1024, 'words': len(body.split())})
    json.dump(out, open(idx_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
asyncio.run(main())
