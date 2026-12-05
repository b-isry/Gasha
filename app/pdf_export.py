"""Integrity-hashed evidence PDF. Honest wording: hashes prove integrity only with the original;
Gasha never claims the content is verified. Built in memory, never written to disk."""

import io
from datetime import UTC, datetime
from xml.sax.saxutils import escape

HONEST_NOTICE = (
    "What this record is: a list of SHA-256 fingerprints and short summaries that you chose "
    "to save. Gasha does not keep the messages or images themselves. A fingerprint can show "
    "that a message or screenshot is unchanged only if you still have the original and it is "
    "hashed again (for text: the exact same characters). Gasha has NOT verified the content, "
    "who sent it, or whether it is true. This record is not verified evidence on its own."
)
SUPPORT = (
    "You are not alone, and none of this is your fault. Help: 7711 (free helpline), "
    "991 (police), EWLA (Ethiopian Women Lawyers Association). Talking with a counsellor "
    "or a peer support group can help you recover at your own pace."
)


def evidence_pdf(items: list[dict]) -> bytes:
    # Imported lazily so the bot and API still start if reportlab is missing.
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        title="Personal record",
        author="",
        leftMargin=2 * cm,
        rightMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    body, small = styles["BodyText"], styles["BodyText"].clone("small", fontSize=8, leading=10)
    generated = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")

    story = [
        Paragraph("Personal record", styles["Title"]),
        Paragraph(f"Generated {generated}. Items: {len(items)}.", body),
        Spacer(1, 8),
        Paragraph(f"<b>Please read.</b> {HONEST_NOTICE}", body),
        Spacer(1, 12),
    ]
    if not items:
        story.append(Paragraph("No items saved.", body))
    for i, item in enumerate(items, 1):
        when = escape(item["created_at"][:19].replace("T", " "))
        story += [
            Paragraph(
                f"<b>#{i}</b> &middot; {when} UTC &middot; "
                f"{escape(item['category'])} (level {int(item['threat_level'])})",
                body,
            ),
            Paragraph(escape(item["redacted_summary"]), small),
            Paragraph(
                f'SHA-256: <font name="Courier" size="7">{escape(item["evidence_hash"])}</font>',
                small,
            ),
            Spacer(1, 8),
        ]
    story += [Spacer(1, 12), Paragraph(SUPPORT, small)]
    doc.build(story)
    return buf.getvalue()


# --- Policy / law brief (public) ---------------------------------------------------------

POLICY_SECTIONS = [
    (
        "Why this brief",
        "Women in Ethiopia face online harassment, sextortion, non-consensual sharing of "
        "images, impersonation, stalking, scams and account takeovers. This brief gives "
        "survivors, helpers and decision-makers a short, plain-language starting point.",
    ),
    (
        "Common forms of online harm",
        "Insults and comment raids; sexual harassment; blackmail and sextortion (threats to "
        "share images unless money or more images are sent, often by Telebirr or other mobile "
        "money); stalking across accounts and locations; fake job, modeling and scholarship "
        "offers; login-code phishing and account takeover.",
    ),
    (
        "First steps for a survivor",
        "Don't pay and don't delete. Save the messages, usernames, dates and payment receipts. "
        "Do not reply to the sender. Check privacy settings and active sessions. If you suspect "
        "spyware, talk to a helpline before removing it. If you are in danger, call 991.",
    ),
    (
        "Legal framework (to be verified by the legal lead)",
        "[LEGAL LEAD MUST VERIFY BEFORE USE] Computer Crime Proclamation No. 958/2016 is "
        "expected to cover offences such as illegal access, computer-related threats and "
        "dissemination of obscene or harmful content. Any newer data-protection law and the "
        "relevant Criminal Code provisions must be confirmed (number, year, articles) by the "
        "legal lead. This brief is not legal advice.",
    ),
    (
        "Policy asks",
        "1. Survivor-centred reporting at police and platform level, with trained officers. "
        "2. Fast takedown paths for non-consensual intimate images. "
        "3. Clear rules on preserving digital evidence without forcing survivors to re-share "
        "intimate content. "
        "4. Mobile-money cooperation to trace extortion payments. "
        "5. Digital-safety education in Amharic, Afaan Oromo and other languages.",
    ),
    (
        "Where to get help",
        "7711 (free helpline), 991 (police), EWLA (Ethiopian Women Lawyers Association, free "
        "legal aid). StopNCII.org can help stop intimate images from spreading; the "
        "fingerprint is made on your own device.",
    ),
]


def policy_brief_pdf() -> bytes:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        title="Online harassment: policy and law brief",
        author="Gasha",
        leftMargin=2 * cm,
        rightMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Online harassment against women in Ethiopia", styles["Title"]),
        Paragraph("Policy and law brief · Gasha (demo build)", styles["Italic"]),
        Spacer(1, 10),
    ]
    for heading, text in POLICY_SECTIONS:
        story += [
            Paragraph(escape(heading), styles["Heading2"]),
            Paragraph(escape(text), styles["BodyText"]),
        ]
    doc.build(story)
    return buf.getvalue()
