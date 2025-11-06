# utils/insta_fetcher.py
import instaloader
from time import sleep

def fetch_followers_features(username, max_followers=300, sleep_sec=0.3):
    """
    Fetch follower summary info for a public Instagram username WITHOUT login (Instaloader).
    Returns a list of dicts, each dict has keys:
      'username','followers_count','following_count','posts_count','has_profile_pic','bio','is_verified'
    Notes:
      - This uses instaloader.Profile.get_followers() and extracts available summary fields.
      - max_followers guards speed. Set smaller for faster responses.
    """
    L = instaloader.Instaloader()
    # Do not call L.login() — user wanted no login
    try:
        profile = instaloader.Profile.from_username(L.context, username)
    except Exception as e:
        raise RuntimeError(f"Could not load profile '{username}': {e}")

    followers = profile.get_followers()
    results = []
    count = 0

    for f in followers:
        if count >= max_followers:
            break
        try:
            # 'f' is a Profile object (instaloader Profile)
            # Some attributes might not be present for all objects; use getattr with defaults
            feat = {
                "username": getattr(f, "username", ""),
                "followers_count": int(getattr(f, "followers", 0) or 0),
                "following_count": int(getattr(f, "followees", 0) or getattr(f, "followees", 0) or 0),
                "posts_count": int(getattr(f, "mediacount", 0) or 0),
                "has_profile_pic": 1 if getattr(f, "has_profile_pic", False) else 0,
                "bio": getattr(f, "biography", "") or "",
                "is_verified": 1 if getattr(f, "is_verified", False) else 0
            }
            results.append(feat)
            count += 1
            if sleep_sec:
                sleep(sleep_sec)
        except Exception:
            # skip follower if any unexpected error
            continue

    return results
