"""
Who is making this request?

PLACEHOLDER until Member 1's login system exists. Every loan route already
asks "which user?" through this function, so when real authentication is
ready, only the body of this function changes.
"""

DEV_USER_ID = 1


def get_current_user_id() -> int:
    return DEV_USER_ID