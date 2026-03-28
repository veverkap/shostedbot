"""Fetch today's 'New Project Friday' posts from r/selfhosted."""
from operator import sub

import json
import os
import re
import urllib.request
from datetime import datetime, timezone, timedelta
import praw

URL = "https://www.reddit.com/r/selfhosted/new.json"
HEADERS = {"User-Agent": "reddit-npf-fetcher/1.0"}
FLAIR = "New Project Friday"
GITHUB_RE = re.compile(r"https?://github\.com/[^\s\]\)\,\"\'>]+")


def extract_github_links(selftext):
    return list(dict.fromkeys(GITHUB_RE.findall(selftext)))


def fetch_posts():
    today = datetime.now(timezone.utc).date()
    yesterday = today - timedelta(days=3)
    posts = []
    after = None
    page = 0

    os.makedirs("responses", exist_ok=True)

    while True:
        url = f"{URL}?limit=100"
        if after:
            print(f"Fetching page {page + 1} with after={after}...")
            url += f"&after={after}"

        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read())

        page += 1
        # filename = f"responses/{today}_page{page}.json"
        # with open(filename, "w") as f:
        #     json.dump(data, f, indent=2)
        # print(f"Saved {filename}")

        children = data["data"]["children"]
        if not children:
            break

        found_older = False
        for child in children:
            d = child["data"]
            created = datetime.fromtimestamp(d["created_utc"], tz=timezone.utc)

            if created.date() < yesterday:
                found_older = True
                break

            if d.get("link_flair_text") == FLAIR:
                posts.append({
                    "title": d["title"],
                    "author": d["author"],
                    "score": d["score"],
                    "comments": d["num_comments"],
                    "created": created.strftime("%H:%M UTC"),
                    "url": f"https://reddit.com{d['permalink']}",
                    "github_links": extract_github_links(d.get("selftext", "")),
                })

        after = data["data"].get("after")
        if found_older or not after:
            break

    return today, posts


def main():
#     reddit = praw.Reddit(
#         client_id=os.getenv("OAUTH2_CLIENT_ID"),
#         client_secret=os.getenv("OAUTH2_CLIENT_SECRET"),
#         redirect_uri="http://localhost:8080",
#         user_agent=os.getenv("OAUTH2_USER_AGENT"),
#         refresh_token=os.getenv("OAUTH2_REFRESH_TOKEN"),
#     )
#     # print(reddit.auth.url(scopes=["identity", "read", "submit", "save", "subscribe"], state="random_string", duration="permanent"))
    
#     # print(reddit.auth.authorize(""))
#     # print(reddit.user.me())

#     subreddit = reddit.subreddit("selfhosted")
#     # submission = reddit.submission(id="1rzz3dt")
#     # print(submission.link_flair_text)
#     for submission in subreddit.stream.submissions():
#         if submission.link_flair_text == FLAIR:
#             print(f"Found '{FLAIR}' post: {submission.title} by u/{submission.author} at {datetime.fromtimestamp(submission.created_utc, tz=timezone.utc).strftime('%H:%M UTC')}")
#             # check if it has GitHub links              
#             github_links = extract_github_links(submission.selftext)
#             for link in github_links:
#                 print(f"  - GitHub: {link}")
#             print(f"  - URL: https://reddit.com{submission.permalink}")


# # http://localhost:8080/?state=random_string&code=wnkqMcrUdOv5A990NDUUUSXzOrlPPw#_


    today, posts = fetch_posts()
    # print(f"Found {len(posts)} '{FLAIR}' posts from {today}:\n")

    # print summary sorted by score
    posts.sort(key=lambda p: p["score"], reverse=True)

    # filename = f"{today}.json"
    # with open(filename, "w") as f:
    #     json.dump(posts, f, indent=2)    

    # print the top 10 posts in markdown format
    # print("Top 10 posts in markdown format:\n")
    for i, p in enumerate(posts, 1):
        print(f"{i}. [{p['title']}]({p['url']})")
        print(f"   - u/{p['author']} | {p['score']} pts | {p['comments']} comments | {p['created']}")
        for link in p["github_links"]:
            print(f"   - GitHub: {link}")
        print()


if __name__ == "__main__":
    main()
