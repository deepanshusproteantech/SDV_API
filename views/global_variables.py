from datetime import datetime


blacklisted_tokens = {}


def cleanup_blacklisted_tokens():
    now = datetime.now()
    tokens_to_remove = [token for token, expiry in blacklisted_tokens.items() if expiry < now]
    for token in tokens_to_remove:
        del blacklisted_tokens[token]