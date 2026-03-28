# #!/usr/bin/env python3
# """Fetch today's 'New Project Friday' posts from r/selfhosted."""

# import json
# import os
# import re
# import urllib.request
# from datetime import datetime, timezone, timedelta

# URL = "https://www.reddit.com/r/selfhosted/new.json"
# HEADERS = {"User-Agent": "reddit-npf-fetcher/1.0"}
# FLAIR = "New Project Friday"
# GITHUB_RE = re.compile(r"https?://github\.com/[^\s\]\)\,\"\'>]+")


# def extract_github_links(selftext):
#     return list(dict.fromkeys(GITHUB_RE.findall(selftext)))


# def fetch_posts():
#     today = datetime.now(timezone.utc).date()
#     yesterday = today - timedelta(days=3)
#     posts = []
#     after = None
#     page = 0

#     os.makedirs("responses", exist_ok=True)

#     while True:
#         url = f"{URL}?limit=100"
#         if after:
#             print(f"Fetching page {page + 1} with after={after}...")
#             url += f"&after={after}"

#         req = urllib.request.Request(url, headers=HEADERS)
#         with urllib.request.urlopen(req) as resp:
#             data = json.loads(resp.read())

#         page += 1
#         filename = f"responses/{today}_page{page}.json"
#         with open(filename, "w") as f:
#             json.dump(data, f, indent=2)
#         print(f"Saved {filename}")

#         children = data["data"]["children"]
#         if not children:
#             break

#         found_older = False
#         for child in children:
#             d = child["data"]
#             created = datetime.fromtimestamp(d["created_utc"], tz=timezone.utc)

#             if created.date() < yesterday:
#                 found_older = True
#                 break

#             if d.get("link_flair_text") == FLAIR:
#                 posts.append({
#                     "title": d["title"],
#                     "author": d["author"],
#                     "score": d["score"],
#                     "comments": d["num_comments"],
#                     "created": created.strftime("%H:%M UTC"),
#                     "url": f"https://reddit.com{d['permalink']}",
#                     "github_links": extract_github_links(d.get("selftext", "")),
#                 })

#         after = data["data"].get("after")
#         if found_older or not after:
#             break

#     return today, posts


# def main():
#     reddit = praw.Reddit(
#         client_id="aDmT8n030H41gf7Ff-GsFQ",
#         client_secret="	MyD7lxokJlRq_-fzNhzdddO-6KY5SQ",
#         user_agent="reddit-npf-fetcher/1.0"
#     )





#     today, posts = fetch_posts()
#     print(f"Found {len(posts)} '{FLAIR}' posts from {today}:\n")

#     # print summary sorted by score
#     posts.sort(key=lambda p: p["score"], reverse=True)

#     filename = f"{today}.json"
#     with open(filename, "w") as f:
#         json.dump(posts, f, indent=2)    

#     # print the top 10 posts in markdown format
#     print("Top 10 posts in markdown format:\n")
#     for i, p in enumerate(posts[:10], 1):
#         print(f"{i}. [{p['title']}]({p['url']})")
#         print(f"   - u/{p['author']} | {p['score']} pts | {p['comments']} comments | {p['created']}")
#         for link in p["github_links"]:
#             print(f"   - GitHub: {link}")
#         print()


# if __name__ == "__main__":
#     main()
