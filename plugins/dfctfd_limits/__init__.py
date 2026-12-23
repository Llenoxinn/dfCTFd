"""Lets a whole room sign in at once.

CTFd counts sign-in attempts per network address: 10 in 5 seconds. A campus often
shares one address, and Docker Desktop shows every player as the same one, so a
room of players would lock itself out. This raises the limits that a room shares
and applies CTFd's original limit to each account name from each address. It is not
a limit across all addresses, because then anyone could lock another team out.

CTFd 3.8.9 has these numbers fixed in its code. When a release adds RATELIMIT_
settings, use those and delete this plugin.
"""

import hashlib

from flask import request

from CTFd.utils.decorators import ratelimit

# endpoint: (requests, seconds) allowed from one network address
SHARED_LIMITS = {
    "auth.login": (300, 10),
    "auth.register": (300, 10),
    "teams.join": (300, 10),
    "auth.confirm": (100, 60),
    "auth.reset_password": (100, 60),
    "events.subscribe": (3000, 60),
}

# endpoint: (field naming the account, requests, seconds)
ACCOUNT_LIMITS = {
    "auth.login": ("name", 10, 5),
    "teams.join": ("name", 10, 5),
    "auth.reset_password": ("email", 10, 60),
}


def raise_limit(view, limit, interval):
    """Change the numbers inside the limiter CTFd already wrapped around a view."""
    while view.__code__.co_name != "ratelimit_function":
        view = view.__wrapped__
    numbers = dict(zip(view.__code__.co_freevars, view.__closure__))
    numbers["limit"].cell_contents = limit
    numbers["interval"].cell_contents = interval


def limit_account():
    if request.method != "POST" or request.endpoint not in ACCOUNT_LIMITS:
        return None
    field, limit, interval = ACCOUNT_LIMITS[request.endpoint]
    account = request.form.get(field, "").strip().casefold()
    if not account:
        return None
    prefix = "account:" + hashlib.sha256(account.encode()).hexdigest()
    return ratelimit(limit=limit, interval=interval, key_prefix=prefix)(lambda: None)()


def load(app):
    for endpoint, (limit, interval) in SHARED_LIMITS.items():
        try:
            raise_limit(app.view_functions[endpoint], limit, interval)
        except (AttributeError, KeyError) as error:
            raise RuntimeError(
                f"CTFd changed how it limits {endpoint}. Update plugins/dfctfd_limits."
            ) from error
    app.before_request(limit_account)
