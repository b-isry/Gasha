"""Bot link & number check. Static advice only; links are shown defanged so they are
never clickable in Gasha's own reply. Nothing is stored or logged."""

from telegram import Update

from app import link_tools
from app.bot.i18n import BADGE_EMOJI, t

SCAM_FLAGS = {"scam", "phishing", "telebirr_extortion"}
_SHOWN = set(link_tools.RED_REASONS + link_tools.YELLOW_REASONS) | {
    "official_domain",
    "could_not_open",
}


def wants_check(update: Update, text: str, flags: list[str]) -> bool:
    """Links always; numbers only in a forwarded message, a scam-looking one, or alone."""
    if link_tools.extract_urls(text) or link_tools.is_bare_number(text):
        return True
    forwarded = bool(getattr(update.message, "forward_origin", None))
    return bool(link_tools.check_numbers(text)) and (forwarded or bool(SCAM_FLAGS & set(flags)))


def _defang(host: str) -> str:
    return host.replace(".", "[.]")


async def link_section(lang: str, text: str) -> str:
    lines: list[str] = []
    result = await link_tools.check_links(text)
    if result["links"]:
        lines += [f"{BADGE_EMOJI[result['badge']]} {t(lang, 'link_' + result['badge'])}"]
        for link in result["links"]:
            shown = [t(lang, "lr_" + r) for r in link["reasons"] if r in _SHOWN]
            lines.append(
                f"• {_defang(link['domain'])}" + (": " + "; ".join(shown) if shown else "")
            )
        lines.append(t(lang, "link_advice"))
    numbers = link_tools.check_numbers(text)
    if numbers:
        if lines:
            lines.append("")
        lines += [f"📞 {t(lang, 'num_' + n['type'])}" for n in numbers]
        lines.append(t(lang, "num_note"))
    return "\n".join(lines)
