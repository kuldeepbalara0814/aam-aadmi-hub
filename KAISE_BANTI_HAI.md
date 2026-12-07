# Short kaise banti hai - poori jankari (7 Dec 2026 tak)

## Roz ka kram
1. LOCK.md padho.
2. Topic: trend/khabar dekho. Teen shart: jeb ya suraksha par asar, official/police se pushti, hamari 4 series me ho.
3. Script: 25-30 second, kahani jaisi, poori Devanagari. Kalpanik naam ho to "udaharan" likho.
4. Kam se kam 2 asli screenshot. Shehar, photo, naam, number dhundhle.
5. Awaaz: Sarvam API (amit_hi_conversational, Bulbul V4 Flash).
6. Cover: PIL se (mkcover.py) - laal/peeli patti, bade shabd, mascot.
7. Video: kit.py + JSON (gate.py pehle jaanchta hai: Hub padha aur style 7 din me repeat nahi).
8. Mascot animation: Flow clip -> anim.py (neela background kaatna, tika hatana, music).
9. QC: frame dekho, awaaz suno, ant jaancho.
10. Upload (malik): title, description, WhatsApp link, pin comment, AI content = Yes, Public.
11. Link aate hi: Drive "2 Upload ho gaye", upload_done.py, hub_publish.py (tracker).

## Commands
    python3 gate.py hubread "LOCK <tareekh>"
    python3 kit.py video.json all      # awaaz + video
    python3 kit.py video.json build    # sirf video (awaaz dobara kharch nahi)
    python3 anim.py                    # animation + music
    python3 upload_done.py <id> "<naam>" HH:MM
    python3 hub_publish.py             # tracker + git

## Tools
| Tool | Kaam | Kharcha |
|---|---|---|
| Claude Code (Ruflo) | script, build, tracker | subscription |
| Sarvam API | awaaz | lagbhag Rs 1-2 per Short |
| ffmpeg + libass, Python PIL | video, cover, graphic | muft |
| Google Flow (Veo 3.1 Lite) | mascot harkat | 10 credit per clip |
| Pixabay Music | background music (volume lagbhag 15%) | muft |
| Web search, ors.gov.in jaise portal | pushti aur screenshot | muft |
| Gemini, AI Studio, Muse, Indus, Duet | review aur idea | unke apne plan |

## 7 Dec ki seekh
- Pehle poori script aur animation ka plan tay karo; aakhri ghante me badlav se galti hoti hai.
- Flow clip shaam 5 baje se pehle banao. Clip ke shuru me cream background aa sakta hai: pehla 1.3 second chhodo.
- Phone ka file manager purani file ki jankari dikha sakta hai: har sudhaar naye naam se do.
- AI review kabhi purani file par ho sakta hai: file ka naam aur lambai milao.
- Mascot ke bhav badalna chalega; pehchan aur kapde nahi.
- Aaj ki video me jaani hui kami: lagbhag 9.5 second par pal bhar cream dabba; andar ke drishya sade.

## Bina Claude ke (12-13 Dec ke baad)
Scripts scripts/ folder me hain. Unme phone ke raaste likhe hain aur awaaz wali tts.py repo me nahi hai (key se judi). Bina Claude ke chalane ka test abhi nahi hua.
