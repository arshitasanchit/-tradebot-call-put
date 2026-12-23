# YOUTUBE ANTI-BLOCKING POLICY — 18 RULES (permanent, har session me padhna)

Source: pichli chats ka proven safar (obscura saga + burst-block proofs). Commit se pehle bhi ye rules the, ab permanent.

## CORE PACING
1. **1 request = 1 video, gap 60s+** — burst = flag (4-ek-saath = RequestBlocked, proof hai).
2. **Cooldown ladder:** block hua to 60s → 5min → 30min wait. Instant-retry dosh badhata hai.
3. **Control-test pehle:** naya error aaye to sabse pehle 1 famous video (dQw4w9WgXcQ) se check — tool ka dosh ya IP ka.
4. **Cache compulsory:** transcript 1 baar mila = turant save; dobara fetch = bekaar risk. Resume-safe manifest.
5. **Captions-band pe 1 hi try:** TranscriptsDisabled permanent error hai, retry nahi.
6. **CF-site = 1 attempt/hour:** interstitial loop me atkoge to IP aur jalega.
7. **Mirror max 2 instances:** poora mirror-list scan mat karo.
8. **Same domain pe hammering nahi** (2 tools bhi ek saath nahi): ek rasta, ek time.
9. **Har block errorbox me log** (errorbox.jsonl): pattern track — kab kya block hua.
10. **ToS-safe sabse upar:** DRM bypass nahi, login-cookies nahi, reverse nahi — sirf public videos + official caption endpoints.

## SAFETY
11. Public videos only. Private/members-only pe ek try, phir chhod do.
12. UTC-raat timing (00:00-06:00 UTC) pe blocks dheele — heavy jobs wahan.
13. Shell-page / "unusual traffic" = IP-limited — aage mat maro, cooldown.
14. Escalation = ghanton ka gap; IP fix nahi hota, delay hi hathiyar hai.
15. Alternative-source shift allowed (RSS → API → mirror), par ek time pe ek hi.
16. Report me hamesha SACH: kitne mile, kitne block, kitne pending-verify.
17. Video-listing bhi request hai — listing bhi pacing rules ke andar.
18. Ek session me realistic target: ~50-100 transcripts/hour max (60s gap). Zyada promise nahi.

## PROVEN PIPELINE (pichli chat ka winner)
- Winner: `youtube-transcript-api` (pip), 1 video + 60s gap. yt-dlp sab clients pe bot-wall.
- obscura = kholne wala (JS/CF), transcript-API = nikaalne wala — combo tabhi jab API fail.
- Datacenter-IP pe YouTube/CF IP-reputation pe rokte hain — stealth fingerprint se nahi tootega.
- Invidious/Piped mirrors, tactiq, kome.ai = mare hue / rate-limited (pichli chat me proven).
- Transcript-sites (youtubetotranscript.com = CF loop; youtubetranscript.com = Firestore private API) = dead ends.
