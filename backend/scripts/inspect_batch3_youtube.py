import urllib.request, re, json
for pid in ['PLW8ml9R4TLmOs2ST111yFd-f28TcgRb4d','PLW8ml9R4TLmNA2UKuj2w1rTm-7kI4bpYL','9h4UKJs7Me8','ln_8M7oMbXI']:
    try:
        if len(pid)==11:
            url=f'https://www.youtube.com/watch?v={pid}'
        else:
            url=f'https://www.youtube.com/playlist?list={pid}'
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        html=urllib.request.urlopen(req,timeout=40).read().decode('utf-8','ignore')
    except Exception as e:
        print(pid,'FETCH ERR',e); continue
    print('===',pid,'len',len(html))
    t=re.search(r'<title>([^<]+)</title>',html)
    print(' title tag:', t.group(1) if t else None)
    chan=re.search(r'"channelName":\{"runs":\[\{"text":"([^"]+)"',html) or re.search(r'<meta name="author" content="([^"]+)"',html) or re.search(r'"ownerChannelName":"([^"]+)"',html)
    if chan: print(' channel:',chan.group(1))
    dur=re.search(r'"lengthSeconds":"(\d+)"',html)
    if dur: print(' lengthSeconds:',dur.group(1))
    m=re.search(r'ytInitialData\s*=\s*(\{.*?\});</script>',html,re.S)
    if m:
        try:
            d=json.loads(m.group(1)); s=json.dumps(d)
            vids=list(dict.fromkeys(re.findall(r'"videoId":\s*"([A-Za-z0-9_-]{11})"',s)))
            titles=re.findall(r'"text":\s*"([^"]{8,140})"',s)
            print(' videoIds:',vids[:20],'count',len(vids))
            # try structured playlist extraction
            def walk(o):
                if isinstance(o,dict):
                    if 'playlistPanelVideoRenderer' in o:
                        r=o['playlistPanelVideoRenderer']
                        vid=r.get('videoId')
                        tt=''.join(x.get('text','') for x in r.get('title',{}).get('runs',[]))
                        ln=r.get('lengthText',{}).get('simpleText')
                        yield (vid,tt,ln)
                    for v in o.values(): yield from walk(v)
                elif isinstance(o,list):
                    for v in o: yield from walk(v)
            items=list(walk(d))
            for it in items[:25]: print('  ',it)
            if not items:
                print(' titles sample:',titles[:25])
        except Exception as e: print(' parse err',e)
