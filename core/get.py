import requests, re, time, urllib.parse, hashlib
from http.cookies import SimpleCookie
from . import log

logger = log.log.logger("Get")
User_Agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

def w_rid(param):
    """处理参数并返回包含 w_rid 和 wts 的参数字典。"""
    param = dict(param)
    e = "7cd084941338484aae1ad9425b84077c4932caff0ff746eab6f01bf08b70ac45"
    c = ''.join([e[i] for i in
                 [46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5, 49, 33, 9, 42, 19, 29, 28, 14,
                  39, 12, 38, 41, 13, 37, 48, 7, 16, 24, 55, 40, 61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56,
                  59, 6, 63, 57, 62, 11, 36, 20, 34, 44, 52]])
    c = c[:32]
    param["wts"] = int(time.time())
    f = [f"{urllib.parse.quote(str(k), safe='')}={urllib.parse.quote(str(v), safe='')}" for k, v in sorted(param.items())]
    y = '&'.join(f)
    param["w_rid"] = hashlib.md5((y + c).encode("utf-8")).hexdigest()
    return param

class get:
    def __init__(self, config=None):
        self.session = requests.Session()
        if config and config.get("cookie", ""):
            self.cookies(config.get("cookie", ""))
        self.session.headers['User-Agent'] = User_Agent
    def cookies(self, cookie):
        """
        设置cookies
        :param cookie: 字符串形式的cookie，例如 "key1=value1; key2=value2"
        """
        cookie_obj = SimpleCookie()
        cookie_obj.load(cookie)
        for key, morsel in cookie_obj.items():
            self.session.cookies.set(key, morsel.value)
    def _checkHttp(self, response, tag="请求"):
        """检查 HTTP 状态码，允许短链重定向。"""
        if response.status_code in (200, 301, 302, 303, 307, 308):
            return True
        elif response.status_code == 403:
            logger.error(f"[{tag}]请求被拒绝，可能需要登录或检查权限({response.status_code})")
        elif response.status_code == 404:
            logger.error(f"[{tag}]请求的资源不存在({response.status_code})")
        elif response.status_code == 500:
            logger.error(f"[{tag}]服务器内部错误({response.status_code})")
        else:
            logger.error(f"[{tag}]请求失败，未知状态码({response.status_code})")
        raise requests.HTTPError(
            f"{tag}请求失败，HTTP {response.status_code}: {response.reason}",
            response=response,
        )
    def _request(self, tag, method, url, **kwargs):
        """统一发送请求：捕获网络异常并检查 HTTP 状态。"""
        try:
            req = self.session.request(method, url, **kwargs)
        except Exception as e:
            logger.error(f"[{tag}]请求失败:{e}")
            return None
        try:
            self._checkHttp(req, tag)
        except requests.HTTPError:
            return None
        return req
    def _json(self, tag, req):
        """安全解析 JSON 响应。"""
        try:
            return req.json()
        except Exception as e:
            logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
            return None

    def Vrecommend(self, ps=10, clear=True):
        """推荐视频"""
        tag = "推荐视频"
        req = self._request(tag, "GET", f"https://api.bilibili.com/x/web-interface/wbi/index/top/feed/rcmd?ps={ps}&web_location=1430650&y_num=3&fresh_type=4&feed_version=V8&fresh_idx_1h=1&fetch_row=4&fresh_idx=1&brush=1&device=win&homepage_ver=1&last_y_num=4&screen=329-565&seo_info=&tt_exp=&uniq_id=1314743959197")
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                if data['code'] == 0:
                    row = [{"title": item['title'], "bvid": item['bvid'], "pic": item['pic'], "upname": item['owner']['name'], "upid": item['owner']['mid'],
                    "cid": item['cid']} for item in data['data']['item'] if item['goto'] != 'ad']
                    return row
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def videoInfo(self, bvid, clear=True):
        """视频信息"""
        req = self._request("视频信息", "GET", f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}")
        if req is None:
            return None
        data = self._json("视频信息", req)
        if data is None:
            return None
        if clear:
            try:
                if data['code'] == 0:
                    row = data['data']
                    return {"title": row['title'], "aid": row["aid"], "pic": row['pic'],
                           "owner": row['owner']['name'], "upid": row['owner']['mid'],
                           "duration": row['duration'], "desc": row['desc'],
                           "view": row['stat']['view'], "cid": row['cid']}
            except Exception as e:
                logger.error(f"[视频信息]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def search(self, keyword, page=1, clear=True):
        """搜索视频"""
        tag = "搜索视频"
        params = {"keyword": keyword, "search_type": "video", "page": page}
        params = w_rid(params)
        req = self._request(tag, "GET", "https://api.bilibili.com/x/web-interface/search/type", params=params)
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                row = []
                if data['code'] == 0:
                    for item in data['data']['result']:
                        t = re.sub(r'<[^>]+>', "", item.get('title', ''))
                        row.append({"title": t, "bvid": item.get('bvid'), "pic": item.get('pic'), "upname": item.get('author')})
                    return row
                return data
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def UFL(self, upmid, clear=True):
        """获取用户收藏夹列表"""
        tag = "收藏夹列表"
        req = self._request(tag, "GET", f"https://api.bilibili.com/x/v3/fav/folder/created/list-all?up_mid={upmid}")
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                if data['code'] == 0 and data['data'] is not None:
                    return [{"title": item['title'], "id": item['id'], "count": item["media_count"], "type": "mb"}
                            for item in data['data']['list']]
                return None
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def FI(self, mid, pn=1, keyword="", ps=25, clear=True):
        """获取收藏夹内容"""
        tag = "收藏夹内容"
        req = self._request(tag, "GET", f"https://api.bilibili.com/x/v3/fav/resource/list?media_id={mid}&pn={pn}&ps={ps}&keyword={keyword}")
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                return data['data']
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def send_vc(self, oid, message, csrf, clear=True):
        """发送评论"""
        tag = "发送评论"
        params = {"oid": oid, "type": 1, "message": message, "csrf": csrf}
        req = self._request(tag, "POST", "https://api.bilibili.com/x/v2/reply/add", params=params)
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                if data['code'] == 0:
                    return {"status": data['data']['success_toast'],
                            "message": data['data']['reply']['content']['message'], "oid": oid}
                return data
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def aw(self, clear=True):
        """稍后再看列表"""
        tag = "稍后再看"
        req = self._request(tag, "GET", "https://api.bilibili.com/x/v2/history/toview")
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                if data['code'] == 0:
                    return [{"title": item['title'], "bvid": item['bvid'], "pic": item['pic'],
                             "upname": item['owner']['name'], "cid": item.get('cid'), "aid": item.get('aid')}
                            for item in data['data']['list']]
                return data
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data['data']['list'] if data.get('code') == 0 else data

    def Uinfo(self, uid, clear=True):
        """获取用户信息"""
        tag = "用户信息"
        params = {"mid": uid, "token": "", "platform": "web", "web_location": 1550101}
        params = w_rid(params)
        req = self._request(tag, "GET", "https://api.bilibili.com/x/space/wbi/acc/info", params=params)
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        try:
            return data['data'] if clear and data['code'] == 0 else data
        except Exception as e:
            logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
            return None

    def likeL(self, uid, clear=True):
        """获取用户点赞视频列表"""
        tag = "点赞视频"
        req = self._request(tag, "GET", f"https://api.bilibili.com/x/space/like/video?vmid={uid}")
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                return [{"bvid": i['bvid'], "title": i['title'], "pic": i['pic'], "upname": i['owner']['name'],
                         "upid": i['owner']['mid'], "aid": i['aid'], "tag": None}
                        for i in data['data']['list']]
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def coinL(self, uid, clear=True):
        """获取用户投币视频列表"""
        tag = "投币视频"
        req = self._request(tag, "GET", f"https://api.bilibili.com/x/space/coin/video?vmid={uid}")
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                return [{"bvid": i['bvid'], "title": i['title'], "pic": i['pic'], "upname": i['owner']['name'],
                         "upid": i['owner']['mid'], "aid": i['aid'], "tag": None} for i in data['data']]
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def follow(self, uid, page=1, ps=50, clear=True):
        """获取用户关注列表"""
        tag = "关注列表"
        req = self._request(tag, "GET", f"https://api.bilibili.com/x/relation/followings?vmid={uid}&pn={page}&ps={ps}")
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                if data['code'] == 0:
                    return {i['mid']: i['uname'] for i in data['data']['list']}
                return data
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def fans(self, uid, page=1, ps=50, clear=True):
        """获取用户粉丝列表"""
        tag = "粉丝列表"
        params = w_rid({"vmid": uid, "ps": ps, "pn": page, "platform": "web", "web_location": 1550101})
        req = self._request(tag, "GET", "https://api.bilibili.com/x/relation/fans", params=params)
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                if data['code'] == 0:
                    return {i['mid']: i['uname'] for i in data['data']['list']}
                return data
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def UW(self, uid, page=1, clear=True):
        """获取用户作品列表"""
        tag = "用户作品"
        params = {"mid": uid, "pn": page, "ps": "50", "order": "pubdate",
                  "platform": "web", "web_location": 1550101}
        params = w_rid(params)
        req = self._request(tag, "GET", "https://api.bilibili.com/x/space/wbi/arc/search", params=params)
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                if data['code'] == 0:
                    return [{'bvid': i['bvid'], 'title': i['title'], 'aid': i['aid']}
                            for i in data['data']['list']['vlist']]
                return data
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def Vtag(self, bvid, clear=True):
        """获取视频标签"""
        tag = "视频标签"
        req = self._request(tag, "GET", f"https://api.bilibili.com/x/web-interface/view/detail/tag?bvid={bvid}")
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                return [tag["tag_name"] for tag in data['data']]
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def send_C(self, aid, mid, csrf, type=True):
        """收藏/取消收藏"""
        tag = "收藏操作"
        Url = "https://api.bilibili.com/medialist/gateway/coll/resource/deal"
        if not type:
            params = {"rid": aid, "type": 2, "del_media_ids": mid, "csrf": csrf}
        else:
            params = {"rid": aid, "type": 2, "add_media_ids": mid, "csrf": csrf}
        req = self._request(tag, "POST", Url, params=params)
        if req is None:
            return None
        return self._json(tag, req)

    def su2u(self, url, clear=True):
        """短链转BV号"""
        tag = "短链解析"
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        req = self._request(tag, "GET", url, allow_redirects=False)
        if req is None:
            return None
        if clear:
            try:
                location = req.headers.get('Location', '')
                bv_match = re.search(r'/video/(BV[0-9A-Za-z]+)', location)
                if bv_match:
                    return bv_match.group(1)

                match = re.search(r'(?:href=["\']([^"\']+)|url=([^"\']+))', req.text)
                decoded_url = urllib.parse.unquote(next((v for v in match.groups() if v), '')) if match else ''
                bv_match = re.search(r'/video/(BV[0-9A-Za-z]+)', decoded_url)
                if bv_match:
                    return bv_match.group(1)

                bv_match = re.search(r'(BV[0-9A-Za-z]{10})', req.text)
                return bv_match.group(1) if bv_match else None
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return {"status": req.status_code, "location": req.headers.get('Location'), "text": req.text}

    def history(self, max_id=0, view_at=0, ps=30, type="all", clear=True):
        """获取历史记录"""
        tag = "历史记录"
        req = self._request(tag, "GET", f"https://api.bilibili.com/x/web-interface/history/cursor?max={max_id}&view_at={view_at}&ps={ps}")
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                row = data['data']
                rl = [{"title": i['title'], "bvid": i['history']['bvid'], "cid": i['history']['cid'],
                       "upname": i['author_name'], "upid": i['author_mid'], "pic": i['cover']} for i in row['list']]
                return {"max_id": row['cursor']['max'], "view_at": row['cursor']['view_at'],
                        "list": rl, "business": row['cursor']['business'], "ps": row['cursor']['ps']}
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def followInfo(self, uid):
        """获取用户关注统计信息"""
        tag = "关注统计"
        req = self._request(tag, "GET", f"https://api.bilibili.com/x/relation/stat?vmid={uid}")
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        try:
            return data['data'] if data['code'] == 0 else data
        except Exception as e:
            logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
            return None

    def Vurl(self, bvid, cid, clear=True):
        """获取视频播放地址"""
        tag = "播放地址"
        req = self._request(tag, "GET", f"https://api.bilibili.com/x/player/playurl?bvid={bvid}&cid={cid}&fnval=16&fourk=1")
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                return data['data']
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def readList(self, id, clear=True):
        """获取专栏文集"""
        tag = "专栏文集"
        req = self._request(tag, "GET", f"https://api.bilibili.com/x/article/list/web/articles?id={id}")
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                data = data['data']
                return {"name": data['list']['name'], "pic": data['list']['image_url'],
                        "upid": data['list']['mid'], "list": data['articles']}
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
        return data

    def uReadList(self, uid, clear=True):
        """获取用户专栏文集列表"""
        tag = "用户专栏文集"
        params = w_rid({"mid": uid})
        req = self._request(tag, "GET", "https://api.bilibili.com/x/article/up/lists", params=params)
        if req is None:
            return None
        data = self._json(tag, req)
        if data is None:
            return None
        if clear:
            try:
                return data['data']['lists']
            except Exception as e:
                logger.error(f"[{tag}]解析失败:{e}\n原始数据:{req.text}")
                return None
