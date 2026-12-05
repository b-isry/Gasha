// UI strings: English, Amharic, Afaan Oromo. Amharic/Oromo drafts need native review.

export const LANGS = [
  ['en', 'English'],
  ['am', 'አማርኛ'],
  ['om', 'Afaan Oromoo'],
];

export function pickLang() {
  const code = (navigator.language || 'en').slice(0, 2);
  return LANGS.some(([c]) => c === code) ? code : 'en';
}

const STRINGS = {
  en: {
    pg_title: 'Check before posting',
    pg_privacy: 'Your photo never leaves this phone. Nothing is uploaded or saved.',
    pg_pick: 'Choose a photo',
    pg_caption: 'Caption (optional)',
    pg_caption_ph: 'What will you write with the photo?',
    pg_check: 'Check and clean',
    pg_working: 'Checking…',
    pg_clear: 'Clear',
    pg_green: 'Looks safe to post',
    pg_yellow: 'Think before posting',
    pg_red: 'Risky: fix before posting',
    pg_found: 'What we found in the original:',
    pg_none: 'No hidden location or device details found.',
    pg_gps: 'Hidden GPS location (about {lat}, {lon}). Anyone can read it.',
    pg_device: 'Phone model: {device}',
    pg_time: 'Date and time taken: {time}',
    pg_unknown: 'Hidden details could not be read for this file type.',
    pg_caption_found: 'In your caption:',
    r_phone_number: 'a phone number',
    r_id_number: 'an ID or account number',
    r_address: 'your address or that you are home alone',
    r_location_word: 'a place name (kebele, street, campus…)',
    pg_cleaned: '✓ Clean copy ready: location and device details removed.',
    pg_cleaned_check: 'Checked again: the clean copy has no hidden details.',
    pg_download: 'Save clean copy',
    pg_share: 'Share clean copy',
    pg_tip: 'Also look at the background: house numbers, school or work uniforms, signs and landmarks can show where you are.',
    pg_error: 'This photo could not be opened. Try a JPEG or PNG.',
  },
  am: {
    pg_title: 'ከመለጠፍሽ በፊት ፈትሺ',
    pg_privacy: 'ፎቶሽ ከዚህ ስልክ በፍጹም አይወጣም። ምንም አይላክም ወይም አይቀመጥም።',
    pg_pick: 'ፎቶ ምረጪ',
    pg_caption: 'የፎቶ ጽሑፍ (አማራጭ)',
    pg_caption_ph: 'ከፎቶው ጋር ምን ትጽፊያለሽ?',
    pg_check: 'ፈትሺ እና አጽጂ',
    pg_working: 'እየፈተሸ ነው…',
    pg_clear: 'አጽጂ',
    pg_green: 'ለመለጠፍ ደህና ይመስላል',
    pg_yellow: 'ከመለጠፍሽ በፊት አስቢ',
    pg_red: 'አደገኛ፦ ከመለጠፍሽ በፊት አስተካክዪ',
    pg_found: 'በዋናው ፎቶ ውስጥ ያገኘነው፦',
    pg_none: 'የተደበቀ ቦታ ወይም የስልክ መረጃ አልተገኘም።',
    pg_gps: 'የተደበቀ የGPS ቦታ (በግምት {lat}, {lon})። ማንም ሊያነበው ይችላል።',
    pg_device: 'የስልክ ሞዴል፦ {device}',
    pg_time: 'የተነሳበት ቀን እና ሰዓት፦ {time}',
    pg_unknown: 'ለዚህ የፋይል አይነት የተደበቀ መረጃ ማንበብ አልተቻለም።',
    pg_caption_found: 'በጽሑፍሽ ውስጥ፦',
    r_phone_number: 'ስልክ ቁጥር',
    r_id_number: 'መታወቂያ ወይም የሂሳብ ቁጥር',
    r_address: 'አድራሻሽ ወይም ብቻሽን ቤት መሆንሽ',
    r_location_word: 'የቦታ ስም (ቀበሌ፣ መንገድ፣ ካምፓስ…)',
    pg_cleaned: '✓ ንጹህ ቅጂ ዝግጁ ነው፦ የቦታ እና የስልክ መረጃ ተወግዷል።',
    pg_cleaned_check: 'እንደገና ተፈትሿል፦ ንጹሁ ቅጂ የተደበቀ መረጃ የለውም።',
    pg_download: 'ንጹሁን ቅጂ አስቀምጪ',
    pg_share: 'ንጹሁን ቅጂ አጋሪ',
    pg_tip: 'ከበስተጀርባ ያለውንም ተመልከቺ፦ የቤት ቁጥር፣ የትምህርት ቤት ወይም የስራ ዩኒፎርም፣ ምልክቶች እና ታዋቂ ቦታዎች ያለሽበትን ሊያሳዩ ይችላሉ።',
    pg_error: 'ይህ ፎቶ ሊከፈት አልቻለም። JPEG ወይም PNG ሞክሪ።',
  },
  om: {
    pg_title: 'Osoo hin maxxansiin dura sakatta\'i',
    pg_privacy: 'Suuraan kee bilbila kana irraa gonkumaa hin bahu. Homtuu hin ergamu, hin kuufamu.',
    pg_pick: 'Suuraa filadhu',
    pg_caption: 'Ibsa suuraa (filannoo)',
    pg_caption_ph: 'Suuraa wajjin maal barreessita?',
    pg_check: 'Sakatta\'i fi qulqulleessi',
    pg_working: 'Sakatta\'aa jira…',
    pg_clear: 'Haqi',
    pg_green: 'Maxxansuuf nagaa fakkaata',
    pg_yellow: 'Osoo hin maxxansiin dura yaadi',
    pg_red: 'Balaa qaba: osoo hin maxxansiin dura sirreessi',
    pg_found: 'Suuraa jalqabaa keessatti kan argine:',
    pg_none: 'Bakki dhokataa ykn odeeffannoon bilbilaa hin argamne.',
    pg_gps: 'Bakka GPS dhokataa (gara {lat}, {lon}). Namni kamiyyuu dubbisuu danda\'a.',
    pg_device: 'Moodeela bilbilaa: {device}',
    pg_time: 'Guyyaa fi sa\'aatii itti kaafame: {time}',
    pg_unknown: 'Gosa faayilii kanaaf odeeffannoo dhokataa dubbisuun hin danda\'amne.',
    pg_caption_found: 'Ibsa kee keessatti:',
    r_phone_number: 'lakkoofsa bilbilaa',
    r_id_number: 'lakkoofsa eenyummaa ykn herregaa',
    r_address: 'teessoo kee ykn kophaa kee mana jiraachuu kee',
    r_location_word: 'maqaa bakkaa (ganda, karaa, kampaasii…)',
    pg_cleaned: '✓ Garagalchi qulqulluun qophaa\'eera: odeeffannoon bakkaa fi bilbilaa haqameera.',
    pg_cleaned_check: 'Irra deebi\'ee sakatta\'ameera: garagalchi qulqulluun odeeffannoo dhokataa hin qabu.',
    pg_download: 'Garagalcha qulqulluu kuusi',
    pg_share: 'Garagalcha qulqulluu qoodi',
    pg_tip: 'Duuba suuraas ilaali: lakkoofsa manaa, uffata mana barumsaa ykn hojii, mallattoowwanii fi bakkeewwan beekamoo bakka jirtu agarsiisuu danda\'u.',
    pg_error: 'Suuraan kun banamuu hin dandeenye. JPEG ykn PNG yaali.',
  },
};

export function t(lang, key, vars) {
  let text = (STRINGS[lang] && STRINGS[lang][key]) || STRINGS.en[key] || key;
  if (vars) for (const [k, v] of Object.entries(vars)) text = text.replaceAll(`{${k}}`, v);
  return text;
}

export function addStrings(extra) {
  for (const [lang, table] of Object.entries(extra)) Object.assign(STRINGS[lang], table);
}
