import requests
import base64

# 根据你的站点修改，末尾不要带斜杠
BASE_URL = "https://dolphindb1.atlassian.net/wiki"

def get_session(username, api_token):
    auth_str = f"{username}:{api_token}"
    encoded = base64.b64encode(auth_str.encode("utf-8")).decode("ascii")
    session = requests.Session()
    session.headers.update({
        "Authorization": f"Basic {encoded}",
        "Content-Type": "application/json",
        "X-Atlassian-Token": "no-check"
    })
    return session

def get_page_full(page_id, username, api_token):
    session = get_session(username, api_token)
    url = f"{BASE_URL}/rest/api/content/{page_id}?expand=body.storage,version,title"
    r = session.get(url)
    r.raise_for_status()
    return r.json()

def update_page_metadata(page_id, new_title, new_content, username, api_token):
    """更新现有页面：获取当前版本号并递增"""
    session = get_session(username, api_token)
    
    # 1. 获取当前页面的版本信息
    current_page = get_page_full(page_id, username, api_token)
    current_ver = current_page.get("version", {}).get("number", 1)
    
    # 2. 构造更新载荷
    payload = {
        "id": str(page_id),
        "type": "page",
        "title": new_title,
        "version": {"number": current_ver + 1},
        "body": {
            "storage": {
                "value": new_content,
                "representation": "storage"
            }
        }
    }
    
    url = f"{BASE_URL}/rest/api/content/{page_id}"
    r = session.put(url, json=payload)
    
    if r.status_code != 200:
        err_msg = r.json().get("message", r.text)
        raise RuntimeError(f"API 更新被拒绝: {err_msg}")
    return r.json()

def get_all_pages(space_key, username, api_token):
    session = get_session(username, api_token)
    url = f"{BASE_URL}/rest/api/content/search"
    params = {"cql": f'space = "{space_key}" AND type = page', "limit": 100, "expand": "ancestors"}
    r = session.get(url, params=params)
    r.raise_for_status()
    return r.json().get("results", [])

def get_pages_by_ancestor(space_key, ancestor_id, username, api_token):
    session = get_session(username, api_token)
    url = f"{BASE_URL}/rest/api/content/search"
    params = {"cql": f'space = "{space_key}" AND type = page AND ancestor = "{ancestor_id}"', "limit": 100, "expand": "ancestors"}
    r = session.get(url, params=params)
    r.raise_for_status()
    results = r.json().get("results", [])
    parent = get_page_full(ancestor_id, username, api_token)
    results.append(parent)
    return results