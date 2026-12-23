# Apify se 1,665 missing videos transcribe karne ka runbook

## IMPORTANT: sahi actor chunna
Ye 1,665 videos wo hain jinme **YouTube captions HAIN HI NAHI**.
- Sirf "transcript/captions" nikaalne wale actors FAIL honge (jaise pintostudio/youtube-transcript-scraper)
- Aisa actor chuno jo **audio download + Whisper transcription** karta ho
- Apify Store me search: "youtube audio transcription", "youtube whisper"
- Candidate actors (test 5-10 videos pe pehle):
  - karamelo/youtube-audio-transcription (agar available ho)
  - koi bhi "yt-dlp + whisper" wala actor (unki infra pe bot-gate bypass hota hai)

## Steps (har group ke liye)
1. Apify Console → Actor kholo → Input
2. `groupN_apify_input.json` ka CONTENT paste karo (JSON view me) — ya CSV upload karo
3. Run → output me `transcription`/`text` field aayega per video
4. Output **JSON/CSV download** karke mujhe bhejo (zip ok)
5. Main merge karke corpus me push kar dunga (videoId se match hota hai)

## Batch kharcha (andaza)
- 1,665 videos × avg 15 min audio = ~415 hours audio
- Apify Whisper actors ~$0.5-2 per hour audio ke hisaab se charge karte hain
- Pehle 5-10 video ka TEST run karo, dekho quality + rate, phir full
- Trading channels (group1-3) pehle — news (group4) sabse last
