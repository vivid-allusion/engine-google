PROVIDER_NAME = "Google AI"
PROVIDER_HOMEPAGE = "https://ai.google.dev"
PLATFORM = "google"
API_KEY_ENV_VAR = "GOOGLE_API_KEY"
API_KEY_PATTERN = r"^AIza[A-Za-z0-9_-]{30,}$"
# Where Google AI can be reached and paid for ("global" or "china"); it is not reached from within China.
SERVICE_REGIONS = ("global",)
# ISO 3166-1 alpha-2 codes of countries the Gemini API does not serve.
REFUSED_COUNTRIES = ("CN", "RU", "IR", "KP", "CU", "SY", "BY")
