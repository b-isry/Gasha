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
    "wipe_confirm": "This permanently deletes your Proof Box, Friends Circle and settings. "
    "It cannot be undone.",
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
    "wipe_confirm": "ይህ የማስረጃ ሳጥንሽን፣ የጓደኞች ክበብሽን እና ቅንብሮችሽን እስከመጨረሻው ያጠፋል። መመለስ አይቻልም።",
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
    "wipe_confirm": "Kun Sanduuqa Ragaa, Marsaa Hiriyootaa fi qindaa'ina kee bara baraan haqa. "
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
