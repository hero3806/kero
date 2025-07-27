import requests
from urllib.parse import urlparse

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0 Safari/537.36"
}

response = requests.get("https://www.reddit.com/r/random/", headers=headers, allow_redirects=True)

final_url = response.url
parsed = urlparse(final_url)
parts = parsed.path.split('/')

if len(parts) > 2 and parts[1] == 'r' and parts[2].lower() != "random":
    subreddit = parts[2]
    print(f"Random subreddit: r/{subreddit}")
else:
    print("Reddit returned r/random again. Final URL:", final_url)