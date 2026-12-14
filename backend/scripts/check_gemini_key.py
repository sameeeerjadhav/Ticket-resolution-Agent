"""Check Gemini API key format without printing the secret."""

from app.core.config import settings

key = settings.gemini_api_key or ""
stripped = key.strip().strip('"').strip("'")
print("len=", len(key))
print("stripped_len=", len(stripped))
print("has_whitespace=", key != key.strip())
print("has_quotes=", key[:1] in {'"', "'"} or key[-1:] in {'"', "'"})
print("prefix=", stripped[:7] if len(stripped) >= 7 else "short")
print(
    "placeholder=",
    stripped.lower()
    in {
        "your-gemini-api-key-here",
        "changeme",
        "",
        "none",
        "null",
        "api_key",
    },
)
