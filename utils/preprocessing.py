# utils/preprocessing.py

def extract_features_from_dict(follower):
    followers_count = int(follower.get("followers_count", 0))
    following_count = int(follower.get("following_count", 0))
    posts_count = int(follower.get("posts_count", 0))
    has_profile_pic = int(follower.get("has_profile_pic", 0))
    is_verified = int(follower.get("is_verified", 0))

    return [
        followers_count,
        following_count,
        posts_count,
        has_profile_pic,
        is_verified
    ]
