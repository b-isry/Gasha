"""Optional AI deep check. Off by default; rule-based checks always run without it.

When AI_MODE=hosted and AI_API_KEY is set, a *redacted* copy of a message may be sent to
a third-party model (Gemini), only after per-use consent. Output is enum-only.
"""
