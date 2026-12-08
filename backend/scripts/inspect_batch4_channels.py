import urllib.request, re
for vid in ['LCgL-bqbXy4','a52iyBC6PtU','2mUMjh8nCvM','h_Rb9WSznU4','aL5M73f0KFA','sEDtpqZZm5g','inNT_p4Rj6w','GkIigVOKAhg','jAXPAeTJBcI']:
    try:
        html=urllib.request.urlopen(urllib.request.Request(f'https://www.youtube.com/watch?v={vid}',headers={'User-Agent':'Mozilla/5.0'}),timeout=40).read().decode('utf-8','ignore')
    except Exception as e:
        print(vid,'ERR',e); continue
    pats=[r'"author":"([^"]+)"', r'"ownerChannelName":"([^"]+)"', r'<meta name="author" content="([^"]+)"', r'"channelName":"([^"]+)"', r'"runs":\[\{"text":"([^"]+)","navigationEndpoint"']
    found=None
    for p in pats:
        m=re.search(p,html)
        if m: found=m.group(1); break
    print(vid,'channel:',found)
