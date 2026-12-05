// On-device caption rules (mirror of app/classifier.py post_risk). The caption never leaves
// the phone. Word lists are a demo starter set and need native-speaker review.

const PHONE_RE = /(?:\+?251|\b0)[\s-]?[79]\d{2}[\s-]?\d{3}[\s-]?\d{3}\b/g;
const ID_RE = /\b\d{8,}\b/;
const ADDRESS = [
  'my address', 'i live at', 'i live in', 'near my house', 'home alone', 'right now at',
  'አድራሻዬ', 'ቤቴ', 'ሰፈሬ', 'adrashaye', 'sefere', 'teessoo koo', 'mana koo',
];
const LOCATION = [
  'street', 'kebele', 'woreda', 'sub city', 'subcity', 'campus', 'dorm',
  'ቀበሌ', 'ወረዳ', 'ክፍለ ከተማ', 'kifle ketema', 'ganda', 'aanaa',
];

const GEEZ = /[ሀ-፿]/;

function has(text, terms) {
  return terms.some((term) => {
    if (GEEZ.test(term)) return text.includes(term);
    const esc = term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    return new RegExp(`(?<![\\p{L}\\p{N}])${esc}(?![\\p{L}\\p{N}])`, 'u').test(text);
  });
}

export function captionRisk(caption) {
  const text = (caption || '').normalize('NFC').toLowerCase().replace(/\s+/g, ' ').trim();
  const reasons = [];
  if (!text) return { badge: 'green', reasons };
  if (text.match(PHONE_RE)) reasons.push('phone_number');
  if (ID_RE.test(text.replace(PHONE_RE, ' '))) reasons.push('id_number');
  if (has(text, ADDRESS)) reasons.push('address');
  if (has(text, LOCATION)) reasons.push('location_word');
  const red = reasons.some((r) => r !== 'location_word');
  return { badge: red ? 'red' : reasons.length ? 'yellow' : 'green', reasons };
}
