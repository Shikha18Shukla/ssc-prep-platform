import urllib.request, re
ids=['yoUZSp8Wk1E','8VAkHTPTvjo','Y6kOAic17Gg','ptgMV-tuo7A','e1tyMXxL7yQ','9h4UKJs7Me8','ln_8M7oMbXI']
for vid in ids:
    try:
        req=urllib.request.Request(f'https://www.youtube.com/watch?v={vid}',headers={'User-Agent':'Mozilla/5.0'})
        html=urllib.request.urlopen(req,timeout=40).read().decode('utf-8','ignore')
    except Exception as e:
        print(vid,'ERR',e); continue
    t=re.search(r'<title>([^<]+)</title>',html)
    chan=re.search(r'"channelName":\{"runs":\[\{"text":"([^"]+)"',html)
    dur=re.search(r'"lengthSeconds":"(\d+)"',html)
    caps=re.findall(r'"languageCode":"([a-zA-Z-]+)"',html)
    has_caps='"captionTracks"' in html
    print(vid,'|',t.group(1) if t else None,'| channel:',chan.group(1) if chan else None,'| len(s):',dur.group(1) if dur else None,'| captionTracks present:',has_caps,'| caption langs sample:',list(dict.fromkeys(caps))[:6])
