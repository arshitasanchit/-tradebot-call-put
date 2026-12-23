#!/usr/bin/env python3
"""exp293: NEWS-AXIS v0 — FOMC decision-day screen (team-member 'news' ka pehla
tested roop; user order: missing members news/alerts/pelosi add karo).

Data (raw committed harness/data/fomc/):
  fomcdates_1936_2018.csv   returnandrisk/r-code — enddate = decision day,
                            scheduled flag; hum 2016-01..2018-08 slice lete hain
  fomc_decision_dates_2021_2026.json  federalreserve.gov/monetarypolicy/
                            fomccalendars.htm monetary*.htm statement URLs
                            (exact decision dates)
  fomc_monetary_gap_2018_2020.json    24 monetary-statement days (2018-09..2020,
                            incl. unscheduled 2020-03-03/03-15) — verification
                            mixed (kuch non-FOMC statements), isliye alag arm.

SET-SCHED (clean FOMC calendar) = RR scheduled (2016-2018) + fedpage (2021-2026).
SET-GAP = 24 monetary days (2018-09..2020).

Arms (pre-registered, 5 = family, Bonferroni |z|>=2.8):
  F1 fomc_pre     decision-day session-open -> bar-before-14:00ET close
  F2 fomc_post    bar-before-14:00ET close -> session close (2pm statement reaction)
  F3 fomc_r1      decision-day close -> next-day close
  F4 gap_monetary_r1   SET-GAP days close -> next close
  F5 allmonetary_r1    SET-SCHED + SET-GAP close -> next close
Premium est 8x theta 1.2%/1d same template (call-side: 8x*r1 - 1.2).
"""
import csv, glob, json, math, os, statistics
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
CHUNKS = sorted(glob.glob("/tmp/era163_*.csv"))
OUT = os.path.join(HERE, "data", "exp293_news_fomc.json")


def naive(dt):
    return dt if dt.tzinfo is None else dt.replace(tzinfo=None)


def dst_offset_utc(d):
    def nth_sun(year, month, n):
        d0 = datetime(year, month, 1)
        return d0 + timedelta(days=(6 - d0.weekday()) % 7 + 7 * (n - 1))
    return -4 if nth_sun(d.year, 3, 2) + timedelta(hours=2) <= d < nth_sun(d.year, 11, 1) + timedelta(hours=6) else -5


def load_fomc_sets():
    sched, gap = set(), set()
    with open(os.path.join(HERE, "data", "fomc", "fomcdates_1936_2018.csv")) as f:
        for row in csv.DictReader(f):
            end = datetime.strptime(row["enddate"], "%m/%d/%Y")
            if end < datetime(2016, 1, 1) or end > datetime(2018, 8, 31):
                continue
            if row.get("scheduled") == "1":
                sched.add(end.strftime("%Y-%m-%d"))
    with open(os.path.join(HERE, "data", "fomc", "fomc_decision_dates_2021_2026.json")) as f:
        for x in json.load(f):
            sched.add("%s-%s-%s" % (x[:4], x[4:6], x[6:]))
    with open(os.path.join(HERE, "data", "fomc", "fomc_monetary_gap_2018_2020.json")) as f:
        for x in json.load(f):
            gap.add("%s-%s-%s" % (x[:4], x[4:6], x[6:]))
    return sched, gap


def main():
    sched, gap = load_fomc_sets()
    print("SET-SCHED n=%d  SET-GAP n=%d  overlap=%d" % (len(sched), len(gap), len(sched & gap)))
    day_bars = {}
    daily_open = {}
    daily_close = {}
    for path in CHUNKS:
        for row in csv.DictReader(open(path)):
            ts = datetime.fromisoformat(row["timestamp"])
            if ts.tzinfo is not None:
                ts = naive(ts)
            local = ts + timedelta(hours=dst_offset_utc(ts))
            dy = local.strftime("%Y-%m-%d")
            lt = local.hour * 60 + local.minute
            day_bars.setdefault(dy, []).append((lt, float(row["close"])))
            daily_open.setdefault(dy, float(row["open"]))
            daily_close[dy] = float(row["close"])
    days_all = sorted(daily_close)
    nxt = {}
    for i, dy in enumerate(days_all):
        if i + 1 < len(days_all):
            nxt[dy] = days_all[i + 1]
    day_2pm = {}
    for dy, bars in day_bars.items():
        if not bars:
            continue
        pre = [c for lt, c in bars if lt < 14 * 60]
        if pre:
            day_2pm[dy] = pre[-1]
    days_set = set(days_all)

    def build(dset, mode):
        rows = []
        for dy in sorted(dset & days_set):
            p2 = day_2pm.get(dy)
            n = nxt.get(dy)
            if mode == "r1" and n:
                rows.append((dy, (daily_close[n] / daily_close[dy] - 1) * 100.0))
            elif mode == "pre" and p2:
                rows.append((dy, (p2 / daily_open[dy] - 1) * 100.0))
            elif mode == "post" and p2 is not None:
                rows.append((dy, (daily_close[dy] / p2 - 1) * 100.0))
        return rows

    def report(name, rows):
        if not rows:
            out["signals"][name] = {"n": 0}
            print(name, "n=0")
            return
        r1s = [r[1] for r in rows]
        mu, sd = statistics.mean(r1s), statistics.pstdev(r1s)
        pre = [r for r in rows if r[0] < "2022-01-01"]
        post = [r for r in rows if r[0] >= "2022-01-01"]
        s = {"n": len(rows), "avg": round(mu, 4),
             "z": round(sum(r1s) / (sd * math.sqrt(len(r1s))), 2) if sd else None,
             "neg_pct": round(100.0 * sum(1 for x in r1s if x < 0) / len(r1s), 1),
             "pre_n": len(pre), "pre_avg": round(statistics.mean([r[1] for r in pre]), 4) if pre else None,
             "post_n": len(post), "post_avg": round(statistics.mean([r[1] for r in post]), 4) if post else None,
             "worst": round(min(r1s), 2), "best": round(max(r1s), 2),
             "prem_8x_th1p2": round(sum(8.0 * r1 - 1.2 for r1 in r1s), 1)}
        per = {}
        for dy, r1 in rows:
            per.setdefault(dy[:4], []).append(r1)
        s["per_year"] = {y: round(statistics.mean(v), 3) for y, v in sorted(per.items())}
        out["signals"][name] = s
        print(name, s)

    out = {"exp": "exp293", "idea": "news-axis v0: FOMC decision-day screen (news member)",
           "set_sched_n": len(sched), "set_gap_n": len(gap),
           "days_total": len(days_all), "signals": {}}
    base = [(d, (daily_close[nxt[d]] / daily_close[d] - 1) * 100.0) for d in days_all if d in nxt]
    report("baseline_r1", base)
    report("F1_fomc_pre_sched", build(sched, "pre"))
    report("F2_fomc_post", build(sched, "post"))
    report("F3_fomc_r1", build(sched, "r1"))
    report("F4_gap_monetary_r1", build(gap, "r1"))
    report("F5_allmonetary_r1", build(sched | gap, "r1"))
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print("staged ->", OUT)


if __name__ == "__main__":
    main()
