"""Bot strings in English, Amharic and Afaan Oromo.

Wording is neutral (no "GBV" in any notification). Amharic and Oromo drafts
must be reviewed by native speakers before the demo.
"""

LANGS = ("en", "am", "om")
BADGE_EMOJI = {"green": "🟢", "yellow": "🟡", "red": "🔴"}

EN = {
    "start": "Hi. Send or forward any message that worries you, or a screenshot, and I'll "
    "check it. Nothing is saved unless you choose to.",
    "menu": "How can I help?",
    "btn_proof": "🗂 Proof Box",
    "btn_friends": "👭 Friends Circle",
    "btn_boundary": "🛡 Boundary notice",
    "btn_hide": "🙈 Hide",
    "btn_wipe": "🗑 Delete everything",
    "btn_help": "☎️ Help",
    "btn_lang": "🌐 Language",
    "btn_save": "💾 Save to Proof Box",
    "btn_menu": "☰ Menu",
    "lvl_none": "No threat words found",
    "lvl_caution": "Be careful",
    "lvl_rude": "Insult",
    "lvl_sexual_harassment": "Sexual harassment",
    "lvl_blackmail": "Blackmail",
    "lvl_stalking": "Stalking",
    "lvl_physical_danger": "Physical danger",
    "adv_none": "Trust your feelings. If it worries you, you can still save it.",
    "adv_rude": "This is insulting. You don't have to reply. You can block and report.",
    "adv_sexual_harassment": "This is sexual harassment. Don't reply. Save it, then block "
    "and report.",
    "adv_blackmail": "Don't pay, don't delete. Save the proof. StopNCII.org can help stop "
    "images from spreading; the fingerprint is made on your own phone.",
    "adv_stalking": "Save it. Check Telegram privacy settings and active sessions "
    "(Settings → Devices). If you suspect spyware, talk to a helpline before removing it.",
    "adv_physical_danger": "If you are in danger now, call 991 (police). Save this and tell "
    "someone you trust.",
    "adv_scam": "This looks like a job or scholarship scam. Real offers don't ask for fees "
    "up front.",
    "adv_phishing": "Never share login codes. Telegram will never ask for your code.",
    "adv_telebirr_extortion": "Don't send money. Keep Telebirr receipts and numbers as proof.",
    "dont_reply": "💬 You don't need to reply. Silence is safe.",
    "helplines": "Help: 7711 (free helpline), 991 (police), EWLA (Ethiopian Women Lawyers "
    "Association).",
    "screenshot_hashed": "🖼 I made a fingerprint of this screenshot in memory. The image is "
    "not stored. Keep the original.",
    "proof_intro": "The Proof Box keeps only a fingerprint (SHA-256) and a short summary of "
    "each item. It never keeps message text or photos, so keep your originals. It is locked "
    "with a PIN.",
    "btn_create": "Create Proof Box",
    "set_pin": "Send a 4–8 digit PIN. I'll delete your message right away.",
    "set_decoy": "Optional: send a second, different PIN as a decoy (it opens a harmless "
    "notes screen). Send 0 to skip.",
    "pin_invalid": "The PIN must be 4–8 digits.",
    "decoy_same": "The decoy PIN must be different.",
    "box_ready": "✅ Proof Box is ready.",
    "enter_pin": "Send your PIN.",
    "pin_wrong": "Wrong PIN.",
    "locked": "Too many tries. Locked for 15 minutes.",
    "box_open": "🗂 Proof Box: {n} item(s). It locks itself after 5 minutes.",
    "btn_export": "📄 Export PDF",
    "btn_lock": "🔒 Lock",
    "saved": "✅ Saved. Fingerprint: {h}",
    "nothing_pending": "Send me the message or screenshot first.",
    "export_caption": "Your record. PDF SHA-256: {h}",
    "friends_intro": "Friends Circle: up to 3 people you trust. They must accept. They never "
    "see your Proof Box.",
    "btn_invite": "➕ Invite a friend",
    "btn_alert": "🔔 Ask friends to check in",
    "ask_label": "Send a nickname for this friend (only you see it).",
    "invite_link": "Send this link to your friend:\n{link}",
    "max_friends": "You already have 3 friends.",
    "st_pending": "waiting",
    "st_accepted": "accepted",
    "invite_received": "Someone invited you to be a trusted contact on Gasha. You will only "
    "get check-in requests. Accept?",
    "btn_accept": "✅ Accept",
    "accepted": "Thank you. You are now a trusted contact.",
    "invite_invalid": "This link is no longer valid.",
    "alert_sent": "🔔 Sent to {n} friend(s).",
    "no_friends": "No friend has accepted yet.",
    "friend_alert": "🔔 The person who added you as a trusted contact asks you to check in "
    "with them now.",
    "boundary_on": "🛡 Boundary notice is ON. After a check I'll give you one short message "
    "you can copy and send once. I never chat with the sender.",
    "boundary_off": "Boundary notice is OFF.",
    "boundary_hint": "If you want, copy and send this once:",
    "boundary_text": "I am not continuing this conversation. Please stop contacting me.",
    "notes_screen": "📒 Notes\n\nNo notes yet.",
    "decoy_screen": "📒 Notes\n\n• Buy teff and onions\n• Call auntie on Sunday\n"
    "• Pay the electricity bill",
    "note_saved": "✓ Note saved.",
    "wipe_confirm": "This permanently deletes your Proof Box, Friends Circle, support-service "
    "cases and settings. It cannot be undone.",
    "btn_wipe_yes": "Yes, delete everything",
    "btn_cancel": "Cancel",
    "wiped": "Done. Everything is deleted. You can also clear this chat: tap ⋮ → Clear history.",
    "choose_lang": "Choose a language",
    "rate_limited": "Please wait a moment.",
}

AM = {
    "start": "ሰላም። ያሳሰበሽን መልዕክት ወይም ስክሪንሾት ላኪልኝ ወይም አስተላልፊልኝ፤ እፈትሸዋለሁ። ካልመረጥሽ በቀር ምንም አይቀመጥም።",
    "menu": "ምን ላግዝሽ?",
    "btn_proof": "🗂 የማስረጃ ሳጥን",
    "btn_friends": "👭 የጓደኞች ክበብ",
    "btn_boundary": "🛡 የድንበር ማሳሰቢያ",
    "btn_hide": "🙈 ደብቂ",
    "btn_wipe": "🗑 ሁሉንም አጥፊ",
    "btn_help": "☎️ እርዳታ",
    "btn_lang": "🌐 ቋንቋ",
    "btn_save": "💾 በማስረጃ ሳጥን አስቀምጪ",
    "btn_menu": "☰ ዝርዝር",
    "lvl_none": "የሚያሰጋ ቃል አልተገኘም",
    "lvl_caution": "ተጠንቀቂ",
    "lvl_rude": "ስድብ",
    "lvl_sexual_harassment": "ጾታዊ ትንኮሳ",
    "lvl_blackmail": "ማስፈራራት (ብላክሜል)",
    "lvl_stalking": "ክትትል",
    "lvl_physical_danger": "የአካል አደጋ",
    "adv_none": "ስሜትሽን እመኚ። ካሳሰበሽ አሁንም ማስቀመጥ ትችያለሽ።",
    "adv_rude": "ይህ ስድብ ነው። መመለስ የለብሽም። ማገድ እና ሪፖርት ማድረግ ትችያለሽ።",
    "adv_sexual_harassment": "ይህ ጾታዊ ትንኮሳ ነው። አትመልሺ። አስቀምጪው፣ ከዚያ አግጂ እና ሪፖርት አድርጊ።",
    "adv_blackmail": "አትክፈዪ፣ አታጥፊ። ማስረጃውን አስቀምጪ። StopNCII.org ምስሎች እንዳይሰራጩ ሊረዳ "
    "ይችላል፤ አሻራው በራስሽ ስልክ ላይ ነው የሚሰራው።",
    "adv_stalking": "አስቀምጪው። የቴሌግራም ግላዊነት ቅንብሮችን እና ንቁ መሳሪያዎችን (Settings → Devices) "
    "ፈትሺ። ስፓይዌር ከጠረጠርሽ ከማጥፋትሽ በፊት የእርዳታ መስመር አማክሪ።",
    "adv_physical_danger": "አሁን አደጋ ላይ ከሆንሽ 991 (ፖሊስ) ደውዪ። ይህን አስቀምጪ እና ለምታምኚው ሰው ንገሪ።",
    "adv_scam": "ይህ የሀሰት የስራ ወይም የስኮላርሺፕ ማጭበርበር ይመስላል። እውነተኛ እድሎች አስቀድመው ክፍያ አይጠይቁም።",
    "adv_phishing": "የመግቢያ ኮድ ለማንም አታጋሪ። ቴሌግራም ኮድሽን በፍጹም አይጠይቅም።",
    "adv_telebirr_extortion": "ገንዘብ አትላኪ። የቴሌብር ደረሰኞችን እና ቁጥሮችን እንደ ማስረጃ አስቀምጪ።",
    "dont_reply": "💬 መመለስ የለብሽም። ዝምታ ደህንነት ነው።",
    "helplines": "እርዳታ፦ 7711 (ነጻ የእርዳታ መስመር)፣ 991 (ፖሊስ)፣ EWLA (የኢትዮጵያ ሴት የሕግ ባለሙያዎች ማህበር)።",
    "screenshot_hashed": "🖼 የዚህን ስክሪንሾት አሻራ በማስታወሻ (RAM) ውስጥ ሰርቻለሁ። ምስሉ አልተቀመጠም። ዋናውን ያዢ።",
    "proof_intro": "የማስረጃ ሳጥን የእያንዳንዱን ማስረጃ አሻራ (SHA-256) እና አጭር ማጠቃለያ ብቻ ያስቀምጣል። "
    "የመልዕክት ጽሑፍ ወይም ፎቶ በፍጹም አያስቀምጥም፤ ዋናውን ቅጂ ያዢ። በፒን ይቆለፋል።",
    "btn_create": "ሳጥን ፍጠሪ",
    "set_pin": "ከ4–8 አሃዝ ፒን ላኪ። መልዕክትሽን ወዲያው አጠፋዋለሁ።",
    "set_decoy": "አማራጭ፦ ሌላ የተለየ ፒን እንደ ማታለያ ላኪ (ጉዳት የሌለው ማስታወሻ ይከፍታል)። ለመዝለል 0 ላኪ።",
    "pin_invalid": "ፒን ከ4–8 አሃዝ መሆን አለበት።",
    "decoy_same": "የማታለያ ፒን የተለየ መሆን አለበት።",
    "box_ready": "✅ የማስረጃ ሳጥን ዝግጁ ነው።",
    "enter_pin": "ፒንሽን ላኪ።",
    "pin_wrong": "የተሳሳተ ፒን።",
    "locked": "ብዙ ሙከራዎች። ለ15 ደቂቃ ተቆልፏል።",
    "box_open": "🗂 የማስረጃ ሳጥን፦ {n} ማስረጃ። ከ5 ደቂቃ በኋላ ራሱ ይቆለፋል።",
    "btn_export": "📄 PDF አውጪ",
    "btn_lock": "🔒 ቆልፊ",
    "saved": "✅ ተቀምጧል። አሻራ፦ {h}",
    "nothing_pending": "መጀመሪያ መልዕክቱን ወይም ስክሪንሾቱን ላኪልኝ።",
    "export_caption": "የአንቺ መዝገብ። የPDF SHA-256፦ {h}",
    "friends_intro": "የጓደኞች ክበብ፦ እስከ 3 የምታምኛቸው ሰዎች። መቀበል አለባቸው። የማስረጃ ሳጥንሽን በፍጹም አያዩም።",
    "btn_invite": "➕ ጓደኛ ጋብዢ",
    "btn_alert": "🔔 ጓደኞች እንዲያጣሩኝ ጠይቂ",
    "ask_label": "ለዚህ ጓደኛ ቅጽል ስም ላኪ (የምታዪው አንቺ ብቻ ነሽ)።",
    "invite_link": "ይህን ሊንክ ለጓደኛሽ ላኪ፦\n{link}",
    "max_friends": "ቀድሞውኑ 3 ጓደኞች አሉሽ።",
    "st_pending": "በመጠባበቅ ላይ",
    "st_accepted": "ተቀብሏል",
    "invite_received": "አንድ ሰው በጋሻ ላይ የታመነ ግንኙነት እንዲሆኑ ጋብዞዎታል። የሚደርስዎ የ'ደህና ነሽ?' ጥያቄ ብቻ ነው። ይቀበላሉ?",
    "btn_accept": "✅ እቀበላለሁ",
    "accepted": "እናመሰግናለን። አሁን የታመነ ግንኙነት ነዎት።",
    "invite_invalid": "ይህ ሊንክ ከአሁን በኋላ አይሰራም።",
    "alert_sent": "🔔 ለ{n} ጓደኛ ተልኳል።",
    "no_friends": "እስካሁን የተቀበለ ጓደኛ የለም።",
    "friend_alert": "🔔 እርስዎን እንደ ታመነ ግንኙነት ያከለው ሰው አሁን እንዲያገኙት ይጠይቃል።",
    "boundary_on": "🛡 የድንበር ማሳሰቢያ በርቷል። ከፍተሻ በኋላ ገልብጠሽ አንድ ጊዜ የምትልኪው አጭር መልዕክት "
    "እሰጥሻለሁ። ከላኪው ጋር በፍጹም አላወራም።",
    "boundary_off": "የድንበር ማሳሰቢያ ጠፍቷል።",
    "boundary_hint": "ከፈለግሽ ይህን ገልብጠሽ አንድ ጊዜ ላኪ፦",
    "boundary_text": "ይህን ውይይት አልቀጥልም። እባክዎ እኔን ማግኘት ያቁሙ።",
    "notes_screen": "📒 ማስታወሻ\n\nገና ምንም ማስታወሻ የለም።",
    "decoy_screen": "📒 ማስታወሻ\n\n• ጤፍ እና ሽንኩርት መግዛት\n• እሁድ ለአክስቴ መደወል\n• የመብራት ክፍያ መክፈል",
    "note_saved": "✓ ማስታወሻ ተቀምጧል።",
    "wipe_confirm": "ይህ የማስረጃ ሳጥንሽን፣ የጓደኞች ክበብሽን፣ ከድጋፍ ሰጪ ተቋማት ጋር ያሉ ጉዳዮችሽን እና ቅንብሮችሽን "
    "እስከመጨረሻው ያጠፋል። መመለስ አይቻልም።",
    "btn_wipe_yes": "አዎ፣ ሁሉንም አጥፊ",
    "btn_cancel": "ተይው",
    "wiped": "ተጠናቋል። ሁሉም ጠፍቷል። ይህንንም ውይይት ማጽዳት ትችያለሽ፦ ⋮ → Clear history።",
    "choose_lang": "ቋንቋ ምረጪ",
    "rate_limited": "እባክሽ ትንሽ ጠብቂ።",
}

OM = {
    "start": "Akkam. Ergaa ykn suuraa iskiriinii si yaaddessu naaf ergi ykn naaf dabarsi; "
    "nan sakatta'a. Ati yoo hin filanne homtuu hin kuufamu.",
    "menu": "Maal si gargaaru?",
    "btn_proof": "🗂 Sanduuqa Ragaa",
    "btn_friends": "👭 Marsaa Hiriyootaa",
    "btn_boundary": "🛡 Beeksisa Daangaa",
    "btn_hide": "🙈 Dhoksi",
    "btn_wipe": "🗑 Hunda haqi",
    "btn_help": "☎️ Gargaarsa",
    "btn_lang": "🌐 Afaan",
    "btn_save": "💾 Sanduuqa Ragaatti kuusi",
    "btn_menu": "☰ Baafata",
    "lvl_none": "Jechi sodaachisu hin argamne",
    "lvl_caution": "Of eeggadhu",
    "lvl_rude": "Arrabsoo",
    "lvl_sexual_harassment": "Dararaa saalaa",
    "lvl_blackmail": "Doorsisa (blackmail)",
    "lvl_stalking": "Hordoffii",
    "lvl_physical_danger": "Balaa qaamaa",
    "adv_none": "Miira kee amani. Yoo si yaaddesse amma illee kuusuu dandeessa.",
    "adv_rude": "Kun arrabsoo dha. Deebii kennuun dirqama miti. Dhorkuu fi gabaasuu dandeessa.",
    "adv_sexual_harassment": "Kun dararaa saalaa ti. Deebii hin kenniin. Kuusi, achiis dhorki "
    "fi gabaasi.",
    "adv_blackmail": "Hin kaffaliin, hin haqiin. Ragaa kuusi. StopNCII.org suuraaleen akka hin "
    "facaane gargaaruu danda'a; mallattoon bilbila kee irratti hojjetama.",
    "adv_stalking": "Kuusi. Qindaa'ina dhuunfaa Telegram fi meeshaalee seenan (Settings → "
    "Devices) ilaali. Yoo spaayweerii shakkite, osoo hin haqiin dura sarara gargaarsaa mari'adhu.",
    "adv_physical_danger": "Amma balaa keessa yoo jirte, 991 (poolisii) bilbili. Kana kuusi, "
    "nama amantuttis himi.",
    "adv_scam": "Kun gowwoomsaa hojii ykn iskoolarshiippii fakkaata. Carraan dhugaa dursee "
    "kaffaltii hin gaafatu.",
    "adv_phishing": "Koodii seensaa nama tokkoofuu hin qoodin. Telegram yoomiyyuu koodii kee "
    "hin gaafatu.",
    "adv_telebirr_extortion": "Maallaqa hin ergin. Nagahee Telebirr fi lakkoofsota akka "
    "ragaatti kuusi.",
    "dont_reply": "💬 Deebii kennuun si hin barbaachisu. Callisuun nageenya.",
    "helplines": "Gargaarsa: 7711 (sarara gargaarsaa bilisaa), 991 (poolisii), EWLA (Waldaa "
    "Abukaatota Dubartoota Itoophiyaa).",
    "screenshot_hashed": "🖼 Mallattoo suuraa iskiriinii kanaa yaadannoo (RAM) keessatti "
    "hojjedheera. Suuraan hin kuufamne. Kan jalqabaa qabadhu.",
    "proof_intro": "Sanduuqni Ragaa mallattoo (SHA-256) fi cuunfaa gabaabaa qofa kuusa. "
    "Barreeffama ergaa ykn suuraa gonkumaa hin kuusu; kan jalqabaa qabadhu. PIN dhaan cufama.",
    "btn_create": "Sanduuqa uumi",
    "set_pin": "PIN lakkoofsa 4–8 ergi. Ergaa kee battalumatti nan haqa.",
    "set_decoy": "Filannoo: PIN biraa adda ta'e akka gowwoomsaatti ergi (yaadannoo miidhaa hin "
    "qabne bana). Darbuuf 0 ergi.",
    "pin_invalid": "PIN lakkoofsa 4–8 ta'uu qaba.",
    "decoy_same": "PIN gowwoomsaa adda ta'uu qaba.",
    "box_ready": "✅ Sanduuqni Ragaa qophaa'eera.",
    "enter_pin": "PIN kee ergi.",
    "pin_wrong": "PIN dogoggora.",
    "locked": "Yaaliin baay'ateera. Daqiiqaa 15f cufameera.",
    "box_open": "🗂 Sanduuqa Ragaa: ragaa {n}. Daqiiqaa 5 booda ofumaan cufama.",
    "btn_export": "📄 PDF baasi",
    "btn_lock": "🔒 Cufi",
    "saved": "✅ Kuufameera. Mallattoo: {h}",
    "nothing_pending": "Dura ergaa ykn suuraa iskiriinii naaf ergi.",
    "export_caption": "Galmee kee. PDF SHA-256: {h}",
    "friends_intro": "Marsaa Hiriyootaa: hanga nama amanamoo 3. Fudhachuu qabu. Sanduuqa "
    "Ragaa kee gonkumaa hin argan.",
    "btn_invite": "➕ Hiriyaa affeeri",
    "btn_alert": "🔔 Hiriyoonni akka na ilaalan gaafadhu",
    "ask_label": "Hiriyaa kanaaf maqaa masoo ergi (ati qofti argita).",
    "invite_link": "Liinkii kana hiriyaa keetiif ergi:\n{link}",
    "max_friends": "Duraanuu hiriyoota 3 qabda.",
    "st_pending": "eegaa jira",
    "st_accepted": "fudhateera",
    "invite_received": "Namni tokko Gasha irratti nama amanamaa akka taatan isin affeereera. "
    "Gaaffii 'nagaa dha?' qofa isinii dhufa. Ni fudhattuu?",
    "btn_accept": "✅ Nan fudhadha",
    "accepted": "Galatoomaa. Amma nama amanamaa dha.",
    "invite_invalid": "Liinkiin kun hojii hin hojjetu.",
    "alert_sent": "🔔 Hiriyoota {n}f ergameera.",
    "no_friends": "Hanga ammaatti hiriyaan fudhate hin jiru.",
    "friend_alert": "🔔 Namni akka nama amanamaatti isin dabale amma akka isin quunnamtan gaafata.",
    "boundary_on": "🛡 Beeksisni Daangaa banameera. Sakatta'iinsa booda ergaa gabaabaa tokko "
    "kan garagalchitee yeroo tokko ergitu siifan kenna. Nama erge waliin gonkumaa hin haasa'u.",
    "boundary_off": "Beeksisni Daangaa cufameera.",
    "boundary_hint": "Yoo barbaadde, kana garagalchii yeroo tokko ergi:",
    "boundary_text": "Haasaa kana hin itti fufu. Maaloo na quunnamuu dhiisi.",
    "notes_screen": "📒 Yaadannoo\n\nAmma yaadannoon hin jiru.",
    "decoy_screen": "📒 Yaadannoo\n\n• Xaafii fi qullubbii bituu\n• Dilbata adaadaa bilbiluu\n"
    "• Kaffaltii ibsaa kaffaluu",
    "note_saved": "✓ Yaadannoon kuufameera.",
    "wipe_confirm": "Kun Sanduuqa Ragaa, Marsaa Hiriyootaa, dhimmoota tajaajila deeggarsaa fi "
    "qindaa'ina kee bara baraan haqa. "
    "Deebisuun hin danda'amu.",
    "btn_wipe_yes": "Eeyyee, hunda haqi",
    "btn_cancel": "Dhiisi",
    "wiped": "Xumurameera. Hundi haqameera. Haasaa kanas qulqulleessuu dandeessa: ⋮ → "
    "Clear history.",
    "choose_lang": "Afaan filadhu",
    "rate_limited": "Maaloo xiqqoo eegi.",
}

STRINGS = {"en": EN, "am": AM, "om": OM}
LANG_NAMES = {"en": "English", "am": "አማርኛ", "om": "Afaan Oromoo"}


def t(lang: str, key: str, **kwargs) -> str:
    text = STRINGS.get(lang, EN).get(key) or EN[key]
    return text.format(**kwargs) if kwargs else text


# --- M6: channel posting & group comment shield ---------------------------------------
EN.update(
    {
        "channel_howto": "To post to your channel: add @{bot} as an admin of the channel with "
        "the 'Post messages' right. I'll confirm here, then use /post.",
        "channel_linked": "✅ I can now post to “{title}”. Use /post to send a post. "
        "Nothing is posted until you tap “Post now”.",
        "post_send": "Send the text or photo you want to post to “{title}”.",
        "post_as_photo": "Please send it as a photo, not as a file (Telegram removes hidden "
        "location from photos), or clean it first in “Check before posting”.",
        "post_check_green": "Looks safe to post.",
        "post_check_yellow": "Think before posting:",
        "post_check_red": "Risky: this shares personal details:",
        "post_r_phone_number": "a phone number",
        "post_r_id_number": "an ID or account number",
        "post_r_address": "your address or that you are home alone",
        "post_r_location_word": "a place name",
        "btn_post_now": "✅ Post now",
        "post_done": "✅ Posted to “{title}”.",
        "post_failed": "I couldn't post. Check that I'm still an admin with 'Post messages'.",
        "post_cancelled": "Cancelled. Nothing was posted.",
        "shield_on": "🛡 Comment shield is on in “{title}”. I'll remove abusive comments and "
        "send you a short summary here. You won't need to read them.",
        "shield_need_admin": "To shield “{title}”, make me an admin with the 'Delete messages' "
        "right.",
        "shield_group_notice": "🛡 Some comments were removed because they broke this "
        "group's safety rules.",
        "shield_summary": "🛡 “{title}”: I removed {n} comment(s). You don't need to read them.",
        "shield_total": "🛡 “{title}”: {n} comment(s) removed so far.",
        "shield_none": "No shielded groups yet. Add me as an admin of a group to start.",
        "flag_scam": "Scam",
        "flag_phishing": "Login-code trick",
        "flag_telebirr_extortion": "Money demand (Telebirr)",
    }
)
AM.update(
    {
        "channel_howto": "ወደ ቻናልሽ ለመለጠፍ፦ @{bot}ን 'Post messages' ፈቃድ ያለው የቻናሉ አስተዳዳሪ "
        "አድርጊ። እዚህ አረጋግጣለሁ፤ ከዚያ /post ተጠቀሚ።",
        "channel_linked": "✅ አሁን ወደ “{title}” መለጠፍ እችላለሁ። ለመለጠፍ /post ተጠቀሚ። "
        "“አሁን ለጥፍ” እስክትጫኚ ድረስ ምንም አይለጠፍም።",
        "post_send": "ወደ “{title}” መለጠፍ የምትፈልጊውን ጽሑፍ ወይም ፎቶ ላኪ።",
        "post_as_photo": "እባክሽ እንደ ፋይል ሳይሆን እንደ ፎቶ ላኪው (ቴሌግራም ከፎቶ የተደበቀ ቦታን ያስወግዳል)፣ "
        "ወይም መጀመሪያ በ“ከመለጠፍሽ በፊት ፈትሺ” አጽጂው።",
        "post_check_green": "ለመለጠፍ ደህና ይመስላል።",
        "post_check_yellow": "ከመለጠፍሽ በፊት አስቢ፦",
        "post_check_red": "አደገኛ፦ ይህ የግል መረጃ ያጋራል፦",
        "post_r_phone_number": "ስልክ ቁጥር",
        "post_r_id_number": "መታወቂያ ወይም የሂሳብ ቁጥር",
        "post_r_address": "አድራሻሽ ወይም ብቻሽን ቤት መሆንሽ",
        "post_r_location_word": "የቦታ ስም",
        "btn_post_now": "✅ አሁን ለጥፍ",
        "post_done": "✅ ወደ “{title}” ተለጥፏል።",
        "post_failed": "መለጠፍ አልቻልኩም። አሁንም 'Post messages' ፈቃድ ያለኝ አስተዳዳሪ መሆኔን አረጋግጪ።",
        "post_cancelled": "ተሰርዟል። ምንም አልተለጠፈም።",
        "shield_on": "🛡 በ“{title}” የአስተያየት ጋሻ በርቷል። ጸያፍ አስተያየቶችን አስወግዳለሁ፤ አጭር "
        "ማጠቃለያ እዚህ እልክልሻለሁ። እነሱን ማንበብ አያስፈልግሽም።",
        "shield_need_admin": "“{title}”ን ለመጠበቅ 'Delete messages' ፈቃድ ያለው አስተዳዳሪ አድርጊኝ።",
        "shield_group_notice": "🛡 አንዳንድ አስተያየቶች የዚህን ቡድን የደህንነት ደንቦች ስለጣሱ ተወግደዋል።",
        "shield_summary": "🛡 “{title}”፦ {n} አስተያየት አስወግጃለሁ። ማንበብ አያስፈልግሽም።",
        "shield_total": "🛡 “{title}”፦ እስካሁን {n} አስተያየት ተወግዷል።",
        "shield_none": "እስካሁን የተጠበቀ ቡድን የለም። ለመጀመር የቡድን አስተዳዳሪ አድርጊኝ።",
        "flag_scam": "ማጭበርበር",
        "flag_phishing": "የመግቢያ ኮድ ማታለል",
        "flag_telebirr_extortion": "የገንዘብ ጥያቄ (ቴሌብር)",
    }
)
OM.update(
    {
        "channel_howto": "Chaanaalii keetti maxxansuuf: @{bot} mirga 'Post messages' qabu "
        "bulchaa chaanaalichaa godhi. As nan mirkaneessa; achiis /post fayyadami.",
        "channel_linked": "✅ Amma “{title}” irratti maxxansuu nan danda'a. Maxxansuuf /post "
        "fayyadami. Hanga “Amma maxxansi” tuqxutti homtuu hin maxxanfamu.",
        "post_send": "Barreeffama ykn suuraa “{title}” irratti maxxansuu barbaaddu ergi.",
        "post_as_photo": "Maaloo akka faayiliitti osoo hin taane akka suuraatti ergi (Telegram "
        "bakka dhokataa suuraa irraa haqa), ykn dura “Osoo hin maxxansiin dura sakatta'i” "
        "keessatti qulqulleessi.",
        "post_check_green": "Maxxansuuf nagaa fakkaata.",
        "post_check_yellow": "Osoo hin maxxansiin dura yaadi:",
        "post_check_red": "Balaa qaba: kun odeeffannoo dhuunfaa qooda:",
        "post_r_phone_number": "lakkoofsa bilbilaa",
        "post_r_id_number": "lakkoofsa eenyummaa ykn herregaa",
        "post_r_address": "teessoo kee ykn kophaa kee mana jiraachuu kee",
        "post_r_location_word": "maqaa bakkaa",
        "btn_post_now": "✅ Amma maxxansi",
        "post_done": "✅ “{title}” irratti maxxanfameera.",
        "post_failed": "Maxxansuu hin dandeenye. Ammas mirga 'Post messages' qabaachuu koo "
        "mirkaneessi.",
        "post_cancelled": "Haqameera. Homtuu hin maxxanfamne.",
        "shield_on": "🛡 Gaachanni yaadaa “{title}” keessatti banameera. Yaada arrabsoo nan "
        "haqa; cuunfaa gabaabaa as siif nan erga. Isaan dubbisuun si hin barbaachisu.",
        "shield_need_admin": "“{title}” eeguuf, mirga 'Delete messages' qabu bulchaa na godhi.",
        "shield_group_notice": "🛡 Yaadonni tokko tokko seera nageenya garee kanaa waan cabsaniif "
        "haqamaniiru.",
        "shield_summary": "🛡 “{title}”: yaada {n} haqeera. Dubbisuun si hin barbaachisu.",
        "shield_total": "🛡 “{title}”: hanga ammaatti yaadni {n} haqameera.",
        "shield_none": "Hanga ammaatti gareen eegamu hin jiru. Jalqabuuf bulchaa garee na godhi.",
        "flag_scam": "Gowwoomsaa",
        "flag_phishing": "Tooftaa koodii seensaa",
        "flag_telebirr_extortion": "Gaaffii maallaqaa (Telebirr)",
    }
)

# --- M7: optional surveys (pull-only) ---------------------------------------------------
EN.update(
    {
        "btn_surveys": "📋 Optional surveys",
        "survey_offer": "📋 {title}\nAsked by: {org}\nWhy: {purpose}\nAbout {minutes} min, "
        "{n} question(s). Every question can be skipped. Answers are anonymous: no name, "
        "no Telegram ID.",
        "btn_s_start": "▶️ Start",
        "btn_s_skip": "Skip",
        "btn_s_never": "Don't ask again",
        "btn_s_skip_q": "Skip question",
        "btn_s_stop": "Stop",
        "survey_q": "Question {i} of {n}",
        "survey_type_answer": "Type a short answer, or tap Skip question.",
        "survey_thanks": "Thank you. Your answers were saved anonymously.",
        "survey_stopped": "Stopped. Nothing from this survey was saved.",
        "survey_never_ok": "OK, I won't show that survey again.",
        "surveys_none": "No optional surveys right now.",
        "surveys_paused": "Surveys are paused for now. Please take care of yourself first.",
    }
)
AM.update(
    {
        "btn_surveys": "📋 አማራጭ ዳሰሳዎች",
        "survey_offer": "📋 {title}\nየሚጠይቀው፦ {org}\nለምን፦ {purpose}\nበግምት {minutes} ደቂቃ፣ "
        "{n} ጥያቄ። እያንዳንዱን ጥያቄ መዝለል ትችያለሽ። መልሶች ስም-አልባ ናቸው፦ ስም የለም፣ የቴሌግራም መለያ የለም።",
        "btn_s_start": "▶️ ጀምሪ",
        "btn_s_skip": "ዝለዪ",
        "btn_s_never": "ዳግም አትጠይቀኝ",
        "btn_s_skip_q": "ጥያቄውን ዝለዪ",
        "btn_s_stop": "አቁሚ",
        "survey_q": "ጥያቄ {i} ከ{n}",
        "survey_type_answer": "አጭር መልስ ጻፊ፣ ወይም ጥያቄውን ዝለዪ ተጫኚ።",
        "survey_thanks": "እናመሰግናለን። መልሶችሽ ያለ ስም ተቀምጠዋል።",
        "survey_stopped": "ቆሟል። ከዚህ ዳሰሳ ምንም አልተቀመጠም።",
        "survey_never_ok": "እሺ፣ ያንን ዳሰሳ ዳግም አላሳይሽም።",
        "surveys_none": "አሁን ምንም አማራጭ ዳሰሳ የለም።",
        "surveys_paused": "ዳሰሳዎች ለጊዜው ቆመዋል። እባክሽ መጀመሪያ ራስሽን ተንከባከቢ።",
    }
)
OM.update(
    {
        "btn_surveys": "📋 Qorannoowwan filannoo",
        "survey_offer": "📋 {title}\nKan gaafatu: {org}\nMaaliif: {purpose}\nGara daqiiqaa "
        "{minutes}, gaaffii {n}. Gaaffii hunda darbuu dandeessa. Deebiin maqaa malee dha: maqaan "
        "hin jiru, ID Telegram hin jiru.",
        "btn_s_start": "▶️ Jalqabi",
        "btn_s_skip": "Darbi",
        "btn_s_never": "Lammata hin gaafatin",
        "btn_s_skip_q": "Gaaffii darbi",
        "btn_s_stop": "Dhaabi",
        "survey_q": "Gaaffii {i} keessaa {n}",
        "survey_type_answer": "Deebii gabaabaa barreessi, ykn Gaaffii darbi tuqi.",
        "survey_thanks": "Galatoomi. Deebiin kee maqaa malee kuufameera.",
        "survey_stopped": "Dhaabbateera. Qorannoo kana irraa homtuu hin kuufamne.",
        "survey_never_ok": "Tole, qorannoo sana lammata siif hin agarsiisu.",
        "surveys_none": "Amma qorannoon filannoo hin jiru.",
        "surveys_paused": "Qorannoowwan yeroof dhaabbataniiru. Maaloo dura of eeggadhu.",
    }
)

# --- P2: case sharing with a helper & Meta (Facebook Pages) -------------------------------
EN.update(
    {
        "meta_off": "Facebook connection is not set up on this server.",
        "meta_need_account": "First create a Proof Box or Friends Circle, then use /meta.",
        "meta_connect_intro": "Connect a Facebook Page you manage. You log in on Facebook; "
        "Gasha never sees your password. You can disconnect at any time.",
        "btn_meta_connect": "Connect Facebook Page",
        "meta_connected": "Connected Page(s): {n}.",
        "btn_meta_post": "📝 Post to {name}",
        "btn_meta_hide": "🛡 Hide abusive comments on {name}",
        "btn_meta_off": "Disconnect Facebook",
        "meta_send_text": "Send the text to post on {name}.",
        "meta_posted": "✅ Posted.",
        "meta_hidden": "🛡 {name}: checked {checked} comment(s), hid {hidden}. You don't need "
        "to read them.",
        "meta_hide_failed": "I couldn't read comments on {name}. Try reconnecting with /meta.",
        "meta_disconnected": "Disconnected. Gasha deleted the Facebook tokens. You can also "
        "remove the app in Facebook settings.",
    }
)
AM.update(
    {
        "meta_off": "የፌስቡክ ግንኙነት በዚህ አገልጋይ ላይ አልተዘጋጀም።",
        "meta_need_account": "መጀመሪያ የማስረጃ ሳጥን ወይም የጓደኞች ክበብ ፍጠሪ፣ ከዚያ /meta ተጠቀሚ።",
        "meta_connect_intro": "የምታስተዳድሪውን የፌስቡክ ገጽ አገናኚ። የምትገቢው በፌስቡክ ላይ ነው፤ ጋሻ የይለፍ ቃልሽን "
        "በፍጹም አያይም። በማንኛውም ጊዜ ማቋረጥ ትችያለሽ።",
        "btn_meta_connect": "የፌስቡክ ገጽ አገናኚ",
        "meta_connected": "የተገናኙ ገጾች፦ {n}።",
        "btn_meta_post": "📝 ወደ {name} ለጥፊ",
        "btn_meta_hide": "🛡 በ{name} ላይ ጸያፍ አስተያየቶችን ደብቂ",
        "btn_meta_off": "ፌስቡክን አቋርጪ",
        "meta_send_text": "በ{name} ላይ የሚለጠፈውን ጽሑፍ ላኪ።",
        "meta_posted": "✅ ተለጥፏል።",
        "meta_hidden": "🛡 {name}፦ {checked} አስተያየት ተፈትሿል፣ {hidden} ተደብቋል። ማንበብ አያስፈልግሽም።",
        "meta_hide_failed": "በ{name} ላይ ያሉ አስተያየቶችን ማንበብ አልቻልኩም። በ/meta እንደገና አገናኚ።",
        "meta_disconnected": "ተቋርጧል። ጋሻ የፌስቡክ ቶከኖችን አጥፍቷል። መተግበሪያውን ከፌስቡክ ቅንብሮችም ማስወገድ ትችያለሽ።",
    }
)
OM.update(
    {
        "meta_off": "Walqunnamtiin Facebook sarvara kana irratti hin qophoofne.",
        "meta_need_account": "Dura Sanduuqa Ragaa ykn Marsaa Hiriyootaa uumi, achiis /meta "
        "fayyadami.",
        "meta_connect_intro": "Fuula Facebook ati bulchitu walqabsiisi. Facebook irratti seenta; "
        "Gashan jecha darbii kee gonkumaa hin argu. Yeroo kamiyyuu addaan kutuu dandeessa.",
        "btn_meta_connect": "Fuula Facebook walqabsiisi",
        "meta_connected": "Fuulota walqabatan: {n}.",
        "btn_meta_post": "📝 {name} irratti maxxansi",
        "btn_meta_hide": "🛡 {name} irratti yaada arrabsoo dhoksi",
        "btn_meta_off": "Facebook addaan kuti",
        "meta_send_text": "Barreeffama {name} irratti maxxanfamu ergi.",
        "meta_posted": "✅ Maxxanfameera.",
        "meta_hidden": "🛡 {name}: yaada {checked} sakatta'eera, {hidden} dhokseera. Dubbisuun si "
        "hin barbaachisu.",
        "meta_hide_failed": "Yaada {name} irra jiru dubbisuu hin dandeenye. /meta'n irra deebi'ii "
        "walqabsiisi.",
        "meta_disconnected": "Addaan citeera. Gashan tookeenii Facebook haqeera. Appicha "
        "qindaa'ina Facebook keessaas haquu dandeessa.",
    }
)

# --- Support-service cases (two-way, anonymous) -----------------------------------------
EN.update(
    {
        "btn_report": "📨 Contact a support service",
        "rep_intro": "You can send a report to a verified support service: a shelter, child "
        "protection office or legal aid. They will see a case code only, never your name, "
        "number or username. You can write back and forth here. Messages are kept encrypted "
        "and deleted {days} days after the case closes.\n\nWho is this about?",
        "btn_rep_me": "About me",
        "btn_rep_child": "About a child",
        "rep_choose_org": "Choose a service:",
        "rep_no_orgs": "No support service is available here right now.",
        "rep_write": "Write what you want {org} to know, in one message. You don't need to "
        "give your name or number.",
        "rep_with_fingerprint": "The fingerprint of the message you checked will be attached. "
        "The message itself is not sent.",
        "rep_too_short": "Please write a little more.",
        "rep_sent": "Sent. Your case code is {code}. Replies will appear here. You can close "
        "the case at any time.",
        "case_reply_in": "Reply on case {code}:\n\n{text}",
        "btn_case_reply": "↩️ Reply",
        "btn_case_close": "Close case",
        "case_write": "Write your message for case {code}.",
        "case_msg_sent": "Sent to the service.",
        "case_text_only": "Only text can be sent to the service. Photos are never shared.",
        "case_close_confirm": "Close case {code}? The service will not be able to reply after "
        "this.",
        "btn_case_close_yes": "Yes, close it",
        "case_closed_by_you": "Case {code} is closed. You can start a new report from the menu "
        "any time.",
        "case_closed_by_service": "The service has closed case {code}. Thank you for reaching "
        "out. You can start a new report from the menu any time.",
        "case_closed_already": "Case {code} is closed.",
        "case_missing": "This case is no longer available.",
        "contact_offer": "The service on case {code} offers to contact you directly. This is "
        "only your choice. If you want, share how they can reach you. If not, say no.",
        "btn_contact_yes": "Share how to reach me",
        "btn_contact_no": "No, thanks",
        "contact_ask": "Type how they can reach you (phone or @username). I'll delete your "
        "message after sending it.",
        "contact_sent": "Shared with the service on case {code}.",
        "contact_declined": "OK. Nothing was shared.",
        "cases_none": "You have no open cases.",
        "case_line": "Case {code} with {org}",
    }
)
AM.update(
    {
        "btn_report": "📨 የድጋፍ ሰጪ ተቋም አግኚ",
        "rep_intro": "ለተረጋገጠ የድጋፍ ሰጪ ተቋም (መጠለያ፣ የሕፃናት ጥበቃ ቢሮ ወይም የሕግ ድጋፍ) ሪፖርት መላክ "
        "ትችያለሽ። የሚያዩት የጉዳይ ኮድ ብቻ ነው፤ ስምሽን፣ ቁጥርሽን ወይም username-ሽን በፍጹም አያዩም። እዚህ "
        "መልዕክት መለዋወጥ ትችያለሽ። መልዕክቶች ተመስጥረው ይቀመጣሉ፤ ጉዳዩ ከተዘጋ ከ{days} ቀናት በኋላ "
        "ይጠፋሉ።\n\nይህ ስለማን ነው?",
        "btn_rep_me": "ስለ እኔ",
        "btn_rep_child": "ስለ ሕፃን",
        "rep_choose_org": "ተቋም ምረጪ፦",
        "rep_no_orgs": "አሁን እዚህ የሚገኝ የድጋፍ ሰጪ ተቋም የለም።",
        "rep_write": "{org} እንዲያውቀው የምትፈልጊውን በአንድ መልዕክት ጻፊ። ስምሽን ወይም ቁጥርሽን መስጠት "
        "አያስፈልግሽም።",
        "rep_with_fingerprint": "የፈተሽሽው መልዕክት አሻራ ይያያዛል። መልዕክቱ ራሱ አይላክም።",
        "rep_too_short": "እባክሽ ትንሽ ተጨማሪ ጻፊ።",
        "rep_sent": "ተልኳል። የጉዳይ ኮድሽ {code} ነው። መልሶች እዚህ ይመጣሉ። ጉዳዩን በማንኛውም ጊዜ መዝጋት "
        "ትችያለሽ።",
        "case_reply_in": "በጉዳይ {code} ላይ የመጣ መልስ፦\n\n{text}",
        "btn_case_reply": "↩️ መልሺ",
        "btn_case_close": "ጉዳዩን ዝጊ",
        "case_write": "ለጉዳይ {code} መልዕክትሽን ጻፊ።",
        "case_msg_sent": "ለተቋሙ ተልኳል።",
        "case_text_only": "ለተቋሙ መላክ የሚቻለው ጽሑፍ ብቻ ነው። ፎቶዎች በፍጹም አይጋሩም።",
        "case_close_confirm": "ጉዳይ {code} ይዘጋ? ከዚህ በኋላ ተቋሙ መመለስ አይችልም።",
        "btn_case_close_yes": "አዎ፣ ዝጊው",
        "case_closed_by_you": "ጉዳይ {code} ተዘግቷል። በማንኛውም ጊዜ ከዝርዝሩ አዲስ ሪፖርት መጀመር ትችያለሽ።",
        "case_closed_by_service": "ተቋሙ ጉዳይ {code}ን ዘግቶታል። ስላገኘሽን እናመሰግናለን። በማንኛውም ጊዜ "
        "ከዝርዝሩ አዲስ ሪፖርት መጀመር ትችያለሽ።",
        "case_closed_already": "ጉዳይ {code} ተዘግቷል።",
        "case_missing": "ይህ ጉዳይ ከአሁን በኋላ አይገኝም።",
        "contact_offer": "በጉዳይ {code} ላይ ያለው ተቋም በቀጥታ ሊያገኝሽ ይፈልጋል። ይህ ሙሉ በሙሉ ያንቺ "
        "ምርጫ ነው። ከፈለግሽ እንዴት ሊያገኙሽ እንደሚችሉ አጋሪ። ካልፈለግሽ አይ በዪ።",
        "btn_contact_yes": "እንዴት እንደሚያገኙኝ አጋሪ",
        "btn_contact_no": "አይ፣ አመሰግናለሁ",
        "contact_ask": "እንዴት ሊያገኙሽ እንደሚችሉ ጻፊ (ስልክ ወይም @username)። ከላኩት በኋላ መልዕክትሽን "
        "አጠፋዋለሁ።",
        "contact_sent": "በጉዳይ {code} ላይ ላለው ተቋም ተጋርቷል።",
        "contact_declined": "እሺ። ምንም አልተጋራም።",
        "cases_none": "ክፍት ጉዳይ የለሽም።",
        "case_line": "ጉዳይ {code} ከ{org} ጋር",
    }
)
OM.update(
    {
        "btn_report": "📨 Tajaajila deeggarsaa quunnami",
        "rep_intro": "Tajaajila deeggarsaa mirkanaa'eef (bakka itti baqatan, waajjira eegumsa "
        "daa'immanii ykn gargaarsa seeraa) gabaasa erguu dandeessa. Koodii dhimmaa qofa argu; "
        "maqaa, lakkoofsa ykn username kee gonkumaa hin argan. Asitti ergaa walii erguu "
        "dandeessa. Ergaaleen iccitiin kuufamu; dhimmi erga cufamee guyyaa {days} booda "
        "haqamu.\n\nKun waa'ee eenyuuti?",
        "btn_rep_me": "Waa'ee koo",
        "btn_rep_child": "Waa'ee daa'imaa",
        "rep_choose_org": "Tajaajila filadhu:",
        "rep_no_orgs": "Amma asitti tajaajilli deeggarsaa hin jiru.",
        "rep_write": "Wanta {org} akka beeku barbaaddu ergaa tokkoon barreessi. Maqaa ykn "
        "lakkoofsa kee kennuun si hin barbaachisu.",
        "rep_with_fingerprint": "Mallattoon ergaa ati sakatta'de ni walqabata. Ergaan mataan "
        "isaa hin ergamu.",
        "rep_too_short": "Maaloo xiqqoo dabalii barreessi.",
        "rep_sent": "Ergameera. Koodiin dhimma keetii {code} dha. Deebiin asitti mul'ata. "
        "Yeroo kamiyyuu dhimma cufuu dandeessa.",
        "case_reply_in": "Deebii dhimma {code} irratti:\n\n{text}",
        "btn_case_reply": "↩️ Deebisi",
        "btn_case_close": "Dhimma cufi",
        "case_write": "Dhimma {code}f ergaa kee barreessi.",
        "case_msg_sent": "Tajaajilaaf ergameera.",
        "case_text_only": "Tajaajilaaf barreeffama qofatu ergama. Suuraaleen gonkumaa hin "
        "qoodaman.",
        "case_close_confirm": "Dhimmi {code} haa cufamu? Kana booda tajaajilli deebisuu hin "
        "danda'u.",
        "btn_case_close_yes": "Eeyyee, cufi",
        "case_closed_by_you": "Dhimmi {code} cufameera. Yeroo kamiyyuu baafata irraa gabaasa "
        "haaraa jalqabuu dandeessa.",
        "case_closed_by_service": "Tajaajilli dhimma {code} cufeera. Nu quunnamuu keetiif "
        "galatoomi. Yeroo kamiyyuu baafata irraa gabaasa haaraa jalqabuu dandeessa.",
        "case_closed_already": "Dhimmi {code} cufameera.",
        "case_missing": "Dhimmi kun kana booda hin argamu.",
        "contact_offer": "Tajaajilli dhimma {code} irratti kallattiin si quunnamuu barbaada. "
        "Kun filannoo kee qofa. Yoo barbaadde, akkamitti si quunnamuu akka danda'an qoodi. "
        "Yoo hin barbaanne, lakki jedhi.",
        "btn_contact_yes": "Akkaataa na quunnaman qoodi",
        "btn_contact_no": "Lakki, galatoomi",
        "contact_ask": "Akkamitti si quunnamuu akka danda'an barreessi (bilbila ykn "
        "@username). Erga ergee booda ergaa kee nan haqa.",
        "contact_sent": "Tajaajila dhimma {code} irra jiruuf qoodameera.",
        "contact_declined": "Tole. Homtuu hin qoodamne.",
        "cases_none": "Dhimma banaa hin qabdu.",
        "case_line": "Dhimma {code} {org} waliin",
    }
)
