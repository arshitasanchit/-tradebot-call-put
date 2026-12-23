import sys, json, glob, os
sys.path.insert(0, '/workspace/github__arshitasanchit__-tradebot-call-put/harness')
import exp189_batch as E

tag = sys.argv[1]
over = json.loads(sys.argv[2])
E.run_10y(tag, over)
chunks = sorted(glob.glob('/tmp/exp189/%s_*.json' % tag))
chunks = [c for c in chunks if '/y10_' not in c and os.path.basename(c).split('_')[-1].split('.')[0].isdigit()]
net = dd = 0.0; n = 0; shn = 0.0
for c in chunks:
    d = json.load(open(c))
    net += d.get('net', d.get('net_pnl', 0.0))
    dd = min(dd, d.get('worst_dd', d.get('dd', 0.0)))
    n += d.get('n_trades', d.get('n', 0))
    shn += d.get('shadow_net', 0.0)
print('TAG %s chunks=%d net=%.2f worstDD=%.2f trades=%d shadow_net=%.2f' % (tag, len(chunks), net, dd, n, shn))
