# core.get API 文档

本文档对应 `core/get.py`。创建实例时可以传入应用配置，配置中的 `cookie` 会写入会话：

```python
import json
from core.get import get

with open("data/config.json", encoding="utf-8") as file:
    config = json.load(file)

api = get(config)
```

大多数接口支持 `clear=True`：

- `True`：返回精简数据，便于应用直接使用。
- `False`：尽量返回哔哩哔哩原始响应。

接口调用失败时通常返回 `None`；部分接口在精简模式下也会直接返回包含 `code`、`message` 的原始响应或业务响应。需要登录的接口应使用有效的 `SESSDATA`、`bili_jct`、`DedeUserID` 等 Cookie。

## 模块级函数

### `w_rid(param)`

为支持 WBI 签名的接口生成签名参数。

参数：

- `param: dict`：接口的原始请求参数。

返回：

- 新的参数字典，包含：
  - 原始参数；
  - `wts`：当前时间戳；
  - `w_rid`：MD5 签名。

原始输入不会被修改。该函数不直接发起网络请求。

---

## `get` 类

### `_checkHttp(response, tag="请求")`

检查 HTTP 响应状态码。

参数：

- `response`：`requests.Response`。
- `tag: str`：用于日志的接口名称。

允许的状态码包括 `200`、`301`、`302`、`303`、`307`、`308`。其他状态码会记录日志并抛出 `requests.HTTPError`。

### `_request(tag, method, url, **kwargs)`

统一发送网络请求并捕获网络异常。

参数：

- `tag: str`：接口名称。
- `method: str`：HTTP 方法，例如 `GET` 或 `POST`。
- `url: str`：请求地址。
- `**kwargs`：传给 `requests.Session.request()` 的参数。

返回：

- 成功且状态码允许时：`requests.Response`。
- 网络或 HTTP 请求失败时：`None`。

### `_json(tag, req)`

安全解析 JSON 响应。

参数：

- `tag: str`：接口名称。
- `req: requests.Response`：HTTP 响应。

返回：

- 解析成功：JSON 字典。
- 解析失败：`None`。

### `cookies(cookie)`

设置字符串形式的 Cookie。

参数：

- `cookie: str`：分号分隔的 Cookie，例如 `SESSDATA=...; bili_jct=...`。

该方法会解析 Cookie 并写入 `self.session.cookies`。

---

### `Vrecommend(ps=10, clear=True)`

获取推荐视频。

参数：

- `ps: int`：请求的视频数量，默认 `10`。
- `clear: bool`：是否精简返回结果。

精简结果：

```python
[
    {
        "title": str,
        "bvid": str,
        "pic": str,
        "upname": str,
        "upid": int,
        "cid": int,
    }
]
```

失败时返回 `None`；`clear=False` 时返回哔哩哔哩原始响应。

### `videoInfo(bvid, clear=True)`

获取指定视频的基本信息。

参数：

- `bvid: str`：视频 BV 号，例如 `BV1GJ411x7h7`。
- `clear: bool`：是否精简返回结果。

精简结果：

```python
{
    "title": str,
    "aid": int,
    "pic": str,
    "owner": str,
    "upid": int,
    "duration": int,
    "desc": str,
    "view": int,
    "cid": int,
}
```

失败或解析异常时返回 `None`；`clear=False` 时返回原始响应。

### `search(keyword, page=1, clear=True)`

搜索视频。

参数：

- `keyword: str`：搜索关键词。
- `page: int`：页码，默认 `1`。
- `clear: bool`：是否精简返回结果。

精简结果：

```python
[
    {
        "title": str,
        "bvid": str,
        "pic": str,
        "upname": str,
    }
]
```

标题中的 HTML 标签会被移除。接口成功但数据结构异常时可能返回原始响应或 `None`。

### `UFL(upmid, clear=True)`

获取用户创建的收藏夹列表。

参数：

- `upmid: int | str`：用户 MID。
- `clear: bool`：是否精简返回结果。

精简结果：

```python
[
    {
        "title": str,
        "id": int,
        "count": int,
        "type": "mb",
    }
]
```

用户没有收藏夹或数据为空时可能返回 `None`；`clear=False` 时返回原始响应。

### `FI(mid, pn=1, keyword="", ps=25, clear=True)`

获取收藏夹中的视频或资源。

参数：

- `mid: int | str`：收藏夹 ID。
- `pn: int`：页码，默认 `1`。
- `keyword: str`：收藏夹内搜索关键词，默认空字符串。
- `ps: int`：每页数量，默认 `25`。
- `clear: bool`：是否精简返回结果。

精简结果：

- `clear=True`：返回原始响应中的 `data` 字典。
- `clear=False`：返回完整原始响应字典。

典型需要关注的 `data` 字段包括 `info` 和 `medias`。

### `send_vc(oid, message, csrf, clear=True)`

发送视频评论。该方法会产生真实评论，请谨慎调用。

参数：

- `oid: int | str`：评论对象 OID，通常为视频 aid。
- `message: str`：评论内容。
- `csrf: str`：登录用户的 `bili_jct` CSRF 值。
- `clear: bool`：是否精简返回结果。

精简成功结果：

```python
{
    "status": str,
    "message": str,
    "oid": int | str,
}
```

接口失败或解析失败时可能返回原始业务响应或 `None`。需要有效登录 Cookie 和有效 CSRF。

### `aw(clear=True)`

获取稍后再看列表。

参数：

- `clear: bool`：是否精简返回结果。

精简成功结果：

```python
[
    {
        "title": str,
        "bvid": str,
        "pic": str,
        "upname": str,
        "cid": int | None,
        "aid": int | None,
    }
]
```

需要登录；未登录时可能返回包含 `code=-101` 的原始响应。精简模式下非成功响应会直接返回原始字典。

### `Uinfo(uid, clear=True)`

获取用户基本信息。

参数：

- `uid: int | str`：用户 MID。
- `clear: bool`：是否精简返回结果。

精简成功结果：

- `clear=True`：返回原始响应中的 `data` 字典。
- `clear=False`：返回完整原始响应字典。

典型 `data` 字段包括：`mid`、`name`、`face`、`sign`、`level`、`vip`、`birthday` 等。

可能受 WBI 风控影响，失败可能返回 `code=-352`。

### `likeL(uid, clear=True)`

获取用户公开点赞的视频列表。

参数：

- `uid: int | str`：用户 MID。
- `clear: bool`：是否精简返回结果。

精简成功结果：

```python
[
    {
        "bvid": str,
        "title": str,
        "pic": str,
        "upname": str,
        "upid": int,
        "aid": int,
        "tag": None,
    }
]
```

用户未公开点赞列表时可能返回 `code=53013`。`clear=False` 时返回原始响应。

### `coinL(uid, clear=True)`

获取用户公开投币的视频列表。

参数：

- `uid: int | str`：用户 MID。
- `clear: bool`：是否精简返回结果。

精简结果结构与 `likeL` 相同：

```python
[
    {
        "bvid": str,
        "title": str,
        "pic": str,
        "upname": str,
        "upid": int,
        "aid": int,
        "tag": None,
    }
]
```

隐私限制或接口异常时可能返回 `None` 或原始响应。

### `follow(uid, page=1, ps=50, clear=True)`

获取用户关注列表。

参数：

- `uid: int | str`：用户 MID。
- `page: int`：页码，默认 `1`。
- `ps: int`：每页数量，默认 `50`。
- `clear: bool`：是否精简返回结果。

精简成功结果：

```python
{
    "用户MID": "用户名称",
    # 例如：1463042868: "YXSA02"
}
```

未登录或无权访问时可能返回原始响应字典。需要有效登录状态时不要依赖对方未公开关注数据。

### `fans(uid, page=1, ps=50, clear=True)`

获取用户粉丝列表。

参数：

- `uid: int | str`：用户 MID。
- `page: int`：页码，默认 `1`。
- `ps: int`：每页数量，默认 `50`。
- `clear: bool`：是否精简返回结果。

精简结果结构与 `follow` 相同：

```python
{
    "粉丝MID": "粉丝名称",
}
```

方法已加入 WBI 参数签名；仍可能因为风控或 Cookie 状态返回 `code=-352` 或原始响应。

### `UW(uid, page=1, clear=True)`

获取用户作品列表。

参数：

- `uid: int | str`：用户 MID。
- `page: int`：页码，默认 `1`。
- `clear: bool`：是否精简返回结果。

精简成功结果：

```python
[
    {
        "bvid": str,
        "title": str,
        "aid": int,
    }
]
```

使用 WBI 签名接口，并携带基础的 `platform` 和 `web_location` 参数。失败时可能返回原始响应或 `None`。

### `Vtag(bvid, clear=True)`

获取视频标签列表。

参数：

- `bvid: str`：视频 BV 号。
- `clear: bool`：是否精简返回结果。

精简成功结果：

```python
["标签名", "标签名"]
```

`clear=False` 时返回完整原始响应；数据结构异常时返回 `None`。

### `send_C(aid, mid, csrf, type=True)`

收藏或取消收藏视频。该方法会修改用户收藏夹内容，请谨慎调用。

参数：

- `aid: int | str`：视频 aid，不是 bvid。
- `mid: int | str`：目标收藏夹 ID。
- `csrf: str`：登录用户的 `bili_jct`。
- `type: bool`：
  - `True`：收藏；
  - `False`：取消收藏。

返回：

- 成功或业务失败：哔哩哔哩原始 JSON 响应字典。
- 网络或 HTTP 失败：`None`。

需要有效登录 Cookie 和 CSRF。取消收藏时使用 `del_media_ids`，收藏时使用 `add_media_ids`。

### `su2u(url, clear=True)`

将哔哩哔哩短链转换为 BV 号。

参数：

- `url: str`：短链地址，例如 `https://b23.tv/BV1GJ411x7h7`。
- `clear: bool`：是否精简返回结果。

精简成功结果：

```python
"BV1GJ411x7h7"
```

精简失败：`None`。

`clear=False` 返回：

```python
{
    "status": int,
    "location": str | None,
    "text": str,
}
```

当前实现优先读取 `302 Location`，也会尝试解析 HTML 中的跳转地址或正文中的 BV 号。

裸短链域名（如 `https://b23.tv`）不是有效视频短链，通常无法解析。

### `history(max_id=0, view_at=0, ps=30, type="all", clear=True)`

获取登录用户的观看历史。

参数：

- `max_id: int | str`：分页游标，默认 `0`。
- `view_at: int | str`：分页时间游标，默认 `0`。
- `ps: int`：每页数量，默认 `30`。
- `type: str`：保留参数，当前实现未使用。
- `clear: bool`：是否精简返回结果。

精简成功结果：

```python
{
    "max_id": int,
    "view_at": int,
    "list": [
        {
            "title": str,
            "bvid": str,
            "cid": int,
            "upname": str,
            "upid": int,
            "pic": str,
        }
    ],
    "business": str,
    "ps": int,
}
```

需要有效登录 Cookie；未登录时可能返回 `code=-101`。`clear=False` 时返回原始响应。

### `followInfo(uid)`

获取用户关注与粉丝统计信息。

参数：

- `uid: int | str`：用户 MID。

成功结果：哔哩哔哩原始响应中的 `data` 字典，典型字段包括：

```python
{
    "mid": int,
    "following": int,
    "whisper": int,
    "black": int,
    "follower": int,
}
```

接口返回非成功业务码时可能直接返回原始响应字典；解析异常时返回 `None`。

### `Vurl(bvid, cid, clear=True)`

获取视频播放地址和媒体流信息。

参数：

- `bvid: str`：视频 BV 号。
- `cid: int | str`：分 P 的 CID。
- `clear: bool`：是否精简返回结果。

精简成功结果：

- `clear=True`：返回原始响应中的 `data` 字典。
- `clear=False`：返回完整原始响应字典。

典型 `data` 字段包括：

- `quality`：当前画质；
- `accept_quality`：可选画质；
- `accept_description`：画质描述；
- `durl`：普通直链格式；
- `dash`：DASH 格式，包含 `video` 和 `audio` 流；
- `support_formats`：可用格式。

部分画质或媒体格式可能受账号、地区和视频权限限制。

### `readList(id, clear=True)`

获取专栏文集及其文章列表。

参数：

- `id: int | str`：专栏文集 ID。
- `clear: bool`：是否精简返回结果。

精简成功结果：

```python
{
    "name": str,
    "pic": str,
    "upid": int,
    "list": list,
}
```

`list` 是文集中的文章列表，具体字段由哔哩哔哩响应决定。无效文集 ID 或解析异常时返回 `None`；`clear=False` 时返回原始响应。

### `uReadList(uid, clear=True)`

获取用户的专栏文集列表。

参数：

- `uid: int | str`：用户 MID。
- `clear: bool`：是否精简返回结果。

精简成功结果：

- `clear=True`：返回原始响应中的 `data.lists` 列表。
- `clear=False`：返回完整原始响应字典。

用户没有文集时通常返回空列表 `[]`，不代表调用失败。文集列表中的条目通常包含文集名称、封面、ID 和文章数量等字段。

## 通用返回约定

### 成功

- `clear=True`：返回精简数据结构。
- `clear=False`：尽量返回哔哩哔哩完整响应；注意部分方法会在精简逻辑外直接返回原始响应。

### 网络或 HTTP 失败

通常表现为：

- `_request` 捕获异常并返回 `None`；
- `_checkHttp` 对状态码记录日志；
- 调用方法随后返回 `None`。

### 常见业务错误码

- `-101`：账号未登录或登录状态无效。
- `-352`：风控校验失败，通常需要刷新登录状态、WBI 参数或浏览器环境。
- `53013`：用户未公开点赞列表等隐私限制。
- `-400`：请求参数错误。

### 安全提示

`send_vc` 和 `send_C` 会修改账号状态。自动测试时不要真实发送评论或修改收藏夹。Cookie 属于敏感凭据，不应提交到公开仓库或日志中；文档示例不要填入真实 `SESSDATA`、`bili_jct` 和其他登录凭证。
