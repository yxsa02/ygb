# Items 类

`Items` 的实现名为 `items`，位于 `core/data.py`。用于管理具有相同结构的一组字典项，支持主键定位、索引定位、选择、删除、更新和批量查询。

## 基本定义

```python
items(key: list[str], tag: str)
```

- `key`：项的键名列表，第一个键为主键。
- `tag`：项组标签，用于日志和错误提示。

```python
from core.data import items

videos = items(["bvid", "title", "pic"], "video")
```

## 键名规则

构造项组时会校验键名：

- 键表必须是列表或元组。
- 至少包含一个键。
- 键名必须是字符串。
- 不允许重复、空字符串或数字开头的键名。
- 键名必须是合法的 Python 标识符。

第一个键是主键。例如 `bvid` 是主键时，同一项组不能出现重复的 `bvid`。

## 数据项格式

添加的项必须是字典，并且包含键表中的全部字段：

```python
videos.addItem({
    "bvid": "BV1xx411c7mD",
    "title": "示例视频",
    "pic": "https://example.com/cover.jpg"
})
```

项组会校验：

- 项必须是 `dict`。
- 所有声明的键都必须存在。
- 主键不能为 `None`。
- 主键必须可哈希。
- 主键不能重复。

## 创建和批量添加

### 添加单项

```python
videos.addItem({
    "bvid": "BV1xx411c7mD",
    "title": "示例视频",
    "pic": "https://example.com/cover.jpg"
})
```

### 批量添加

```python
videos.addItems([
    {"bvid": "BV111", "title": "视频一", "pic": "pic1"},
    {"bvid": "BV222", "title": "视频二", "pic": "pic2"}
])
```

批量数据必须是列表或元组。

## 查询项

### 获取全部项

```python
all_items = videos.getAll()
```

返回全部项字典组成的列表，保持插入顺序。

### 获取全部项的指定字段

```python
titles = videos.getAll("title")
bvids = videos.getAll(0)
```

第二个参数可以是：

- 字段名，例如 `"title"`。
- 字段索引，例如 `0` 表示第一个键。

### 按索引或主键获取项

```python
item = videos.indexItem(0)
item = videos.indexItem("BV111")
```

获取指定项的字段：

```python
title = videos.indexItem("BV111", "title")
title = videos.indexItem(0, 1)
```

索引超出范围、主键不存在或字段无效时，会抛出异常并记录日志。

## 选择项

### 切换选择状态

```python
videos.choose("BV111")
```

指定项的选择状态会在“选中”和“未选中”之间切换。

### 明确选择或取消选择

```python
videos.choose("BV111", True)   # 选择
videos.choose("BV111", False)  # 取消选择
```

`dotype` 只能是 `True`、`False` 或 `None`。

### 批量选择

```python
videos.choose(["BV111", "BV222"], True)
```

### 全选或取消全选

```python
videos.choose()
```

项组未全选时执行全选，已全选时取消全选。

空项组执行全选操作不会保留任何选择项。

## 获取已选项

### 获取选中项

```python
chosen = videos.getChosen()
```

返回选中项的字典列表。

### 获取选中项的字段

```python
chosen_titles = videos.getChosen("title")
chosen_bvids = videos.getChosen(0)
```

## 删除项

### 删除指定项

```python
videos.delete("BV111")
```

### 按索引删除

```python
videos.delete(0)
```

整数首先按主键匹配；如果整数不是主键，则按索引解析。

### 批量删除

```python
videos.delete(["BV111", "BV222"])
```

### 删除所有已选中项

```python
videos.delete()
```

该操作只删除当前已选中的项，不清空未选中的项。

### 清空整个项组

```python
videos.clear()
```

会同时清空：

- 全部项
- 已选项
- 当前项

## 更新项

```python
videos.update("BV111", "title", "新标题")
```

参数分别是：

- 主键
- 字段名或字段索引
- 新值

主键字段不能通过 `update()` 修改，以避免主键字典与项内字段不一致。需要修改主键时，应先删除原项，再添加包含新主键的新项。

```python
videos.update("BV111", 1, "新标题")
```

## 当前项

通过 `setChosing()` 设置当前项，通过 `getChosing()` 获取当前项主键。

```python
videos.setChosing("BV111")
current_key = videos.getChosing()
```

当前项不存在时会抛出异常。

删除当前项或清空项组时，当前项会被重置为 `None`。

## 遍历与长度

```python
for item in videos:
    print(item["title"])

print(len(videos))
```

- `items` 实现了 `__iter__`，可直接遍历全部项。
- 实现了 `__len__`，可通过 `len(items_obj)` 获取项数量。
- `repr(items_obj)` 会显示标签和当前项数量。

```python
print(videos)
# <Items tag=video count=2>
```

## 异常与日志

项组提供自定义异常：

```python
from core.data import ItemsError
```

实际操作时，常见异常类型包括：

- `TypeError`：类型错误。
- `ValueError`：键名、主键、字段或内容无效。
- `IndexError`：索引越界。
- `ItemsError`：可由调用方作为项组异常的统一类型判断。

所有由 `items` 内部方法主动触发的常见错误都会：

1. 通过 `log` 记录错误日志。
2. 抛出对应异常。

日志部分名格式为：

```text
Items:<tag>
```

例如标签为 `video` 时，日志部分名为 `Items:video`。

## 使用建议

- 推荐始终使用非空且稳定的主键值。
- 主键尽量统一使用字符串或统一使用整数，避免混合类型造成歧义。
- 不要用负数索引作为业务接口，负数索引当前被视为越界。
- 修改主键时不要直接修改字典，使用删除后重新添加的方式。
- 批量删除时传入已有主键或有效索引，避免部分项目在解析过程中抛出异常。
