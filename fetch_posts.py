import json, os, sys, urllib.error, urllib.parse, urllib.request

token = os.environ.get("IG_TOKEN", "").strip()
if not token:
    sys.exit("找不到 IG_TOKEN，請到 repo 的 Settings > Secrets and variables > Actions 新增")

API = "https://graph.facebook.com/v26.0"

def link(path, **params):
    return f"{API}/{path}?" + urllib.parse.urlencode({**params, "access_token": token})

posts = []
def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)

try:
    accounts = get(link("me/assigned_instagram_accounts", fields="id,username"))["data"]
    if not accounts:
        sys.exit("這個權杖沒有指派任何 IG 帳號，請重新產生權杖並勾選你的帳號")
    url = link(f"{accounts[0]['id']}/media", limit=50,
               fields="id,caption,media_type,media_url,thumbnail_url,permalink,timestamp")
    while url:
        page = get(url)
        posts += page["data"]
        url = page.get("paging", {}).get("next")
except urllib.error.HTTPError as e:
    sys.exit(f"Instagram 回傳錯誤 {e.code}：{e.read().decode()}")

with open("posts.json", "w", encoding="utf-8") as f:
    json.dump(posts, f, ensure_ascii=False)
print(f"抓到 {len(posts)} 則貼文")
