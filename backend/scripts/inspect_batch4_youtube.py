import urllib.request, re, json
ids=['LCgL-bqbXy4','a52iyBC6PtU','2mUMjh8nCvM','h_Rb9WSznU4','aL5M73f0KFA','GkIigVOKAhg','sEDtpqZZm5g','inNT_p4Rj6w','jAXPAeTJBcI']
for vid in ids:
    try:
        req=urllib.request.Request(f'https://www.youtube.com/watch?v={vid}',headers={'User-Agent':'Mozilla/5.0'})
        html=urllib.request.urlopen(req,timeout=40).read().decode('utf-8','ignore')
    except Exception as e:
        print(vid,'FETCH ERR',e); continue
    t=re.search(r'<title>([^<]+)</title>',html)
    chan=re.search(r'"channelName":\{"runs":\[\{"text":"([^"]+)"',html) or re.search(r'<meta name="author" content="([^"]+)"',html)
    dur=re.search(r'"lengthSeconds":"(\d+)"',html)
    live=re.search(r'"isLive":true',html)
    caps=re.findall(r'"captionTracks":(\[.*?\])',html,re.S)
    langs=[]
    if caps:
        try:
            tr=json.loads(caps[0]); langs=[(x.get('languageCode'),x.get('kind')) for x in tr]
        except Exception: langs=['unparsed']
    print(vid,'|', (t.group(1) if t else None),'| channel:',chan.group(1) if chan else None,'| len(s):',dur.group(1) if dur else None,'| live:',bool(live),'| captions:',langs[:5])
