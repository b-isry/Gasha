# Demo Runbook — Gasha (ጋሻ)

All demo data is synthetic. Use demo Telegram accounts, a demo channel and a demo group. Never show a real person's messages, photos or numbers.

## 1. Four-person split

| Person | Owns | During the demo |
|---|---|---|
| **A: Backend & bot** | `app/`, bot token, tunnel, env vars, `scripts/review.py` | Runs the server and terminal; approves the application and survey live |
| **B: Frontend & Mini App** | `frontend/`, Photo Guard, landing, hub, researcher hub | Drives the browser: landing form, `/research`, network tab during Photo Guard |
| **C: Safety, research & legal** | `docs/SECURITY_AND_ETHICS.md`, policy brief wording, Amharic/Oromo string review, survey checklist | Verifies legal references before the demo; plays the "researcher" |
| **D: Presenter** | Pitch, slides, timing | Holds "her" phone (demo account) and narrates; keeps to 5 minutes |

## 2. Setup checklist (T-30 min)

1. `pip install -r requirements.txt` (check that `reportlab` is installed) and `cd frontend && npm install && VITE_BOT_USERNAME=<demo_bot> npm run build`.
2. Fill in `.env` (copied from `.env.example`; read automatically): `TELEGRAM_BOT_TOKEN`, `TELEGRAM_WEBHOOK_SECRET`, `GASHA_WEBHOOK_URL=<https tunnel>`, `GASHA_FERNET_KEY`, `GASHA_KEY_SALT`, `GASHA_ADMIN_CHAT_ID`.
3. Fresh database: delete `gasha.db*`, then `uvicorn app.main:app --port 8000` and start the HTTPS tunnel.
4. BotFather: set the Mini App URL to `<tunnel>/miniapp`.
5. On "her" phone: `/start`, pick **English** (the recipe screen appears), tap **➕ Add new recipe**, send PIN `4821` twice, then decoy `1111` (the real menu appears), invite friend phone (C), accept.
6. Add the bot as admin to the demo channel (Post messages) and demo group (Delete messages).
7. Pre-create one fictional researcher (submit the form, `review.py approve`) and one approved survey with 4 synthetic responses, so the 5th unlocks results live.
8. Prepare a test photo **with** GPS EXIF (a demo photo of an object, no faces).
9. Run `pytest -q` and `ruff check .` once. Then don't touch the code.

## 3. Five-minute script

| Time | Who | Action | Say |
|---|---|---|---|
| 0:00–0:30 | D | Landing page on screen | "Gasha means shield. A Telegram helper for women facing online abuse, in Amharic, Afaan Oromo and English." |
| 0:30–1:15 | D | Forward `I will post your photos unless you pay 5000 birr on telebirr` to the bot | 🔴 Blackmail + Telebirr flag. "Calm first steps: don't pay, don't delete. No AI chats with the abuser." |
| 1:15–1:45 | D | Tap **Save to Proof Box**, enter PIN, **Export PDF** | "Only a SHA-256 fingerprint is stored, never the text. The PDF says plainly it is not verified evidence." |
| 1:45–2:10 | D | Tap **🍲 Back to recipes**, type decoy PIN `1111` | Recipe screen, then shopping-list notes. "If someone grabs her phone, they see recipes." Typing the real PIN `4821` brings the menu back. |
| 2:10–2:30 | D → C | **Ask friends to check in** | Friend phone receives a neutral check-in request. "Friends never see the Proof Box." |
| 2:30–3:15 | B | Mini App: pick the GPS photo, caption `Home alone, call me 0911 234 567` | 🔴 GPS + phone + "home alone". Clean copy is re-checked. Network tab shows **no image upload**. |
| 3:15–3:40 | A | In the demo group, a second account posts `send nudes now` | Comment disappears; owner gets a summary with counts only. |
| 3:40–4:30 | C + A | Show `/research`: survey locked at 4/5. D opens **Optional surveys** in the bot, taps Start, answers. Refresh: unlocked aggregates | "Pull-only. No user ID stored. Results only for the owner, only after 5 answers." |
| 4:30–5:00 | D | Run `/wipe` (PIN) | "Real erasure: cascade delete, WAL checkpoint, vacuum." Close with the helplines 7711, 991, EWLA. |

## 4. Fallbacks

- **Tunnel or webhook down:** unset `GASHA_WEBHOOK_URL` and restart. The bot switches to polling.
- **Group delete fails:** show the bot's DM asking for "Delete messages" rights, and explain.
- **PDF 503:** reportlab is missing. Show the proof list and hashes instead.
- **Anything else:** switch to slides.
- **P2 (optional, only if time allows):** responder portal (`review.py create-responder`, Proof Box → Share with a helper, open at `/responder`) and `/meta` with a Meta app-role test account. Otherwise show these on slides.

## 4b. Live test: Mini App (run on a real phone before the demo)

Needs `GASHA_WEBHOOK_URL` set to the public **HTTPS** URL and a fresh `npm run build`. Use synthetic photos and screenshots only.

- [ ] **Open from the bot:** send `/start`. The **📷 Check a photo** button appears under the chat (reply keyboard), and the chat menu button opens the same page. Both open `/miniapp` inside Telegram, not in a browser.
- [ ] **Theme applies:** switch Telegram between light and dark. The page background, text and buttons follow the Telegram theme without reloading.
- [ ] **Back button:** pick a photo. Telegram's Back button appears. Tap it: the screen clears and the button hides.
- [ ] **No image upload:** turn on WebView debugging (Android: Telegram's hidden debug menu, then `chrome://inspect` on a laptop over USB; Telegram Desktop: the experimental "webview inspecting" setting; check Telegram's Mini App docs for the current steps). In the Network tab, run **Check and clean** and **Read text in photo**:
  - every request is a `GET` to our own host, except `telegram.org/js/telegram-web-app.js`;
  - there is no `POST`/`PUT` and no request that carries the image;
  - Application tab: Local Storage is empty, IndexedDB has no databases (Telegram's own script keeps launch parameters in Session Storage only).
- [ ] **First-load size:** the first nudity check downloads about 2.7 MB (gzip) and the first OCR about 6.6 MB. Do both once on venue Wi-Fi before going on stage.
- [ ] **sendData reaches the bot:** open the page from the **📷 Check a photo** reply-keyboard button (not the menu button), read text from a synthetic threat screenshot, tap **Send screenshot text to Gasha for analysis**. The Mini App closes and the bot replies "📷 I checked the text…" with a badge. From the menu button the page explains how to send instead.
- [ ] **Hide:** tap 🙈 Hide. The reply-keyboard button disappears and the notes screen looks ordinary.

## 4c. Live test: Mini App Proof Box (real phone, synthetic data only)

Set up first: in the bot chat, create a Proof Box with a real PIN and a decoy PIN.

- [ ] **Open:** bot menu → **📱 Proof Box app** opens the Mini App on the Proof Box tab (`/miniapp?view=proof#proof`). The tabs switch between photo check and Proof Box.
- [ ] **PIN:** a wrong PIN shows "Wrong PIN, or there is no Proof Box yet". Five wrong PINs show the lockout message with an unlock time (423). Wait or use another account to continue.
- [ ] **List:** the real PIN shows the items saved earlier in the bot (date, category, summary, first 16 characters of the fingerprint).
- [ ] **Add from text:** paste a synthetic threat, pick a category, save. In remote debugging (see 4b), the `POST /api/v1/proof` body has `evidence_hash`, `category`, `size` and **no text**.
- [ ] **Add from photo check:** check a photo → **🗂 Save to Proof Box** → enter PIN → save. The request has the hash and detail codes only, no image.
- [ ] **Export:** **📄 Export PDF** → **Save PDF** opens or downloads `record.pdf` and shows its SHA-256. If the phone blocks the download, use 📄 Export PDF in the bot chat (state this, do not hide it).
- [ ] **Auto-lock:** leave the Proof Box untouched for 5 minutes. It returns to the PIN screen and the list is gone. Switching to the photo tab also locks it.
- [ ] **Decoy PIN:** open with the decoy PIN. The box looks empty, adding "works", and reopening with the real PIN shows the decoy add was not stored.
- [ ] **Wipe:** **🗑 Delete everything** → confirm. The real PIN then gets "Wrong PIN, or there is no Proof Box yet". With the decoy PIN, wipe looks the same but nothing is deleted.
- [ ] **No storage:** Application tab shows empty Local Storage and no IndexedDB; API responses carry `Cache-Control: no-store`.

## 5. Honest limits to state if asked

SQLite is not encrypted at rest (sensitive fields are Fernet-encrypted). Free hosting may lose data on restart. Rate limits and survey opt-outs are in memory. Amharic/Oromo wording and legal references need expert review. The classifier is rule-based and will miss some abuse.
