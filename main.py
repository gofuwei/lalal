from curl_cffi import requests as curl_requests

LEAGUE = "Covens"
# 我们只请求通货这一个分类
url = f"https://poe.ninja/poe1/api/economy/exchange/current/overview?league={LEAGUE}&type=Currency"

print(f"正在请求: {url}")
resp = curl_requests.get(url, impersonate="chrome", timeout=30)

print(f"状态码: {resp.status_code}")

# 只打印前 1000 个字符，防止刷屏
print("返回的数据如下：")
print(resp.text[:1000]) 
