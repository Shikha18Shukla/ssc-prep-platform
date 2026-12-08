import urllib.request, re, json, html as htmllib
from pathlib import Path
OUT=Path(r"C:\Users\shikh\AppData\Local\Temp\opencode\yt_batch3"); OUT.mkdir(parents=True,exist_ok=True)
for vid in ['9h4UKJs7Me8','ln_8M7oMbXI']:
    req=urllib.request.Request(f'https://www.youtube.com/watch?v={vid}',headers={'User-Agent':'Mozilla/5.0'})
    html=urllib.request.urlopen(req,timeout=40).read().decode('utf-8','ignore')
    m=re.search(r'"captionTracks":(\[.*?\])',html,re.S)
    print('===',vid,'captionTracks found:',bool(m))
    if not m: continue
    try: tracks=json.loads(m.group(1))
    except Exception as e: print(' json err',e); continue
    print(' tracks:',[(t.get('languageCode'),t.get('kind'),t.get('vssId')) for t in tracks][:8])
    # prefer manual en, then hi, then en auto
    def pref(t):
        return (0 if t.get('languageCode')=='en' and not t.get('kind') else 1 if t.get('languageCode')=='hi' and not t.get('kind') else 2 if t.get('languageCode')=='en' else 3 if t.get('languageCode')=='hi' else 9)
    tracks.sort(key=pref)
    for t in tracks[:1]:
        base=t.get('baseUrl')
        if not base: continue
        url=base+'&fmt=json3'
        try:
            data=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read().decode('utf-8','ignore')
            d=json.loads(data)
            segs=[]
            for ev in d.get('events',[]):
                txt=''.join(s.get('utf8','') for s in ev.get('segs',[])).replace('\n',' ').strip()
                if txt: segs.append((ev.get('tStartMs',0)/1000.0,txt))
            (OUT/f"{vid}_{t.get('languageCode')}.txt").write_text('\n'.join(f"[{s:.1f}s] {x}" for s,x in segs),encoding='utf-8')
            print(f" fetched {t.get('languageCode')} cues={len(segs)} range={segs[0][0] if segs else None}..{segs[-1][0] if segs else None}")
            for s,x in segs[:6]: print(f"  [{s:.0f}s] {x[:120]}")
            for s,x in segs[-3:]: print(f"  [{s:.0f}s] {x[:120]}")
        except Exception as e: print(' fetch/parse err',e)
