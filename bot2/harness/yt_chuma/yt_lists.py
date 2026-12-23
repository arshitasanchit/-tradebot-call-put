import subprocess, json, time, os, sys
CHANNELS=['BeingTraderOfficial','abhayvarn','ganeshsharmalive','hiteshnanwanilive','intradayartist','iofshindi','learntradingwithkb','learnwithmishan','learnwithrohitsaraf','fastoptionchain','SEBIRegisteredNanditaRai','NiftyLivewithVivek','nitinmurarkanifty','POWEROFSTOCKSBySubasish','Pratyay_028','Quantsapp','ruchirguptatradingandinvesting','ShankysTrading','TheChartistt','THEOPTIONSCHOOLofficial','thetraderoomsss','ThetaGainers','TradeForSure','tradehunter458','Trademintt','Trader_camohit','TRADINGCAFEINDIA','TradingwithGroww','TradeWithVikas29','traddervvipul','wisetrader2020']
TABS=['videos','shorts','streams']
OUT='/workspace/github__arshitasanchit__-tradebot-call-put/bot2/harness/yt_chuma/videos_all.jsonl'
res=open(OUT,'a')
for h in CHANNELS:
    for tab in TABS:
        try:
            p=subprocess.run(['yt-dlp','--no-check-certificates','--flat-playlist','--print','%(id)s\t%(title)s\t%(duration)s',f'https://www.youtube.com/@{h}/{tab}'],capture_output=True,text=True,timeout=180)
            n=0
            for line in p.stdout.splitlines():
                parts=line.split('\t')
                if len(parts)>=2 and parts[0]:
                    n+=1
                    res.write(json.dumps({'ch':h,'tab':tab,'id':parts[0],'title':parts[1],'dur':parts[2] if len(parts)>2 else ''},ensure_ascii=False)+'\n')
            print(f'{h}/{tab}: {n}',flush=True)
        except Exception as e:
            print(f'{h}/{tab}: ERR {str(e)[:80]}',flush=True)
        res.flush(); time.sleep(8)
res.close()
print('LISTING DONE',flush=True)
