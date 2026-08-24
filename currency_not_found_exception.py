class CurrencyNotFoundError(Exception):
    """Raised when no conversion rate exists for the given currency pair."""
    pass