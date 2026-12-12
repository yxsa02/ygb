import json, os, sqlite3
from .log import log
#from typing import Any

class UData:
    """用户数据类,用于管理用户配置数据"""
    configTemplate = {
            "defaultDir": "~",
            "downloadPath": "",
            "usedDownloadPath": [],
            "downloadSaveType": "",
            "transcodeAudio": True
        }
    def __init__(self,path):
        self.path = path
        self.loadConfig()
        self.loadBox()
    def loadBox(self):
        """加载数据"""
        self.box = sqlite3.connect(os.path.join(self.path, 'box.db'))
        with self.box:
            self.box.execute('''CREATE TABLE IF NOT EXISTS uBox (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
            )''')
            self.box.execute('''CREATE TABLE IF NOT EXISTS mBox (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
            )''')
    def loadConfig(self):
        """加载配置数据"""
        try:
            with open(os.path.join(self.path, 'config.json'), 'r', encoding='utf-8') as f:
                fd = json.load(f)
            for key, value in self.configTemplate.items():
                fd.setdefault(key, value)  
        except json.decoder.JSONDecodeError:
            raise ValueError(f"[E] 配置文件格式错误: {self.path}/config.json")       
        except FileNotFoundError:
            fd = self.configTemplate.copy()
            with open(os.path.join(self.path, 'config.json'), 'w', encoding='utf-8') as f:
                json.dump(fd,f, indent=4, ensure_ascii=False)
        self.__config = fd
    def saveConfig(self):
        """保存配置数据"""
        with open(os.path.join(self.path, 'config.json'), 'w', encoding='utf-8') as f:
            json.dump(self.__config,f, indent=4, ensure_ascii=False)
    def getConfig(self, key=None):
        """获取配置数据"""
        if key is None:
            return self.__config
        return self.__config.get(key, None)
    def setConfig(self, key, value):
        """设置配置数据"""
        self.__config[key] = value
    def getBox(self):
        """获取数据"""
        return self.box
    
class ItemsError(Exception):
    """项组操作异常。"""

class items:
    """项组类,用于管理一组具有相同结构的项"""
    def __init__(self,key:list[str],tag:str):
        """
        初始化项组
        :param key: 项组的键表,第一个键为主键
        :param tag: 项组的标签
        """
        self.tag = tag
        self.logger = log.logger(f"Items:{tag}")
        if not isinstance(key, (list, tuple)):
            self._raise_error(TypeError, "项组键表必须是列表或元组")
        if not key:
            self._raise_error(ValueError, "项组至少需要一个键")
        for k in key:
            if not isinstance(k, str):
                self._raise_error(TypeError, f"项组键必须是字符串: {k}")
        if len(set(key)) != len(key):
            self._raise_error(ValueError, "项组有键重复")
        for k in key:
            if not k:
                self._raise_error(ValueError, "项组有键为空")
            if k[0].isdigit():
                self._raise_error(ValueError, f"项组键不能以数字开头: {k}")
            if not k.isidentifier():
                self._raise_error(ValueError, f"项组键无效: {k}")
        self.__key = list(key)
        self.__allItem = {}
        self.__chosenItem = []
        self.__chosingItem = None
    def _raise_error(self, error_type:type[Exception], message:str):
        """记录错误日志并抛出异常。"""
        full_message = f"[{self.tag}] {message}"
        self.logger.error(full_message)
        raise error_type(full_message)
    def _resolve_field_key(self, key):
        if isinstance(key, bool):
            self._raise_error(TypeError, f"键索引类型无效: {type(key).__name__}")
        if isinstance(key, int):
            if key < 0 or key >= len(self.__key):
                self._raise_error(IndexError, f"键索引超出范围: {key}")
            return self.__key[key]
        if isinstance(key, str):
            if key not in self.__key:
                self._raise_error(ValueError, f"键无效: {key}")
            return key
        self._raise_error(TypeError, f"键类型无效: {type(key).__name__}")
    def _resolve_item_key(self, item):
        """整数优先匹配主键；无整数主键时按索引解析。"""
        if isinstance(item, bool):
            self._raise_error(TypeError, f"项索引/主键类型无效: {type(item).__name__}")
        if isinstance(item, int):
            if item in self.__allItem:
                return item
            if item < 0 or item >= len(self.__allItem):
                self._raise_error(IndexError, f"项索引超出范围: {item}")
            return list(self.__allItem.keys())[item]
        if isinstance(item, str):
            if item not in self.__allItem:
                self._raise_error(ValueError, f"项不存在: {item}")
            return item
        try:
            if item in self.__allItem:
                return item
        except Exception:
            pass
        self._raise_error(TypeError, f"项主键/索引类型无效: {type(item).__name__}")
    def __repr__(self):
        return f"<Items tag={self.tag} count={len(self.__allItem)}>"
    def __iter__(self):
        return iter(self.__allItem.values())
    def __len__(self):
        return len(self.__allItem)
    def addItem(self, item:dict):
        """
        添加项到项组
        :param item: 项,必须是字典,且包含所有键
        """
        if not isinstance(item, dict):
            self._raise_error(TypeError, "项必须是字典")
        for k in self.__key:
            if k not in item:
                self._raise_error(ValueError, f"项缺少键: {k}")
        main_key = item[self.__key[0]]
        try:
            hash(main_key)
        except Exception:
            self._raise_error(TypeError, f"项主键不可哈希: {main_key}")
        if main_key is None:
            self._raise_error(ValueError, "项主键不能为空")
        if main_key in self.__allItem:
            self._raise_error(ValueError, f"项主键重复: {main_key}")
        self.__allItem[main_key] = item
    def clear(self):
        """
        清空项组
        """
        self.__allItem.clear()
        self.__chosenItem.clear()
        self.__chosingItem = None
    def choose(self, item:int|str|list|None=None, dotype:bool|None=None):
        """
        选择项
        :param item: 项的主键,或项的索引,或项的列表
        :param dotype: True表示选择,False表示取消选择,None表示切换选择状态
        """
        if dotype is not None and not isinstance(dotype, bool):
            self._raise_error(TypeError, f"dotype类型无效: {type(dotype).__name__}")
        if item is None:
            if set(self.__chosenItem) == set(self.__allItem.keys()) and len(self.__allItem) > 0:
                self.__chosenItem.clear()
            else:
                self.__chosenItem = list(self.__allItem.keys())
            return
        if isinstance(item, list):
            for i in item:
                self.choose(i, dotype)
            return
        main_key = self._resolve_item_key(item)
        if dotype is False:
            if main_key in self.__chosenItem:
                self.__chosenItem.remove(main_key)
        elif dotype is True:
            if main_key not in self.__chosenItem:
                self.__chosenItem.append(main_key)
        elif main_key in self.__chosenItem:
            self.__chosenItem.remove(main_key)
        else:
            self.__chosenItem.append(main_key)
    def delete(self, item:int|str|list|None=None):
        """
        删除项
        :param item: 项的主键,或项的索引,或项的列表
        """
        if item is None:
            if self.__chosingItem in self.__chosenItem:
                self.__chosingItem = None
            for main_key in self.__chosenItem:
                self.__allItem.pop(main_key, None)
            self.__chosenItem.clear()
            return
        if isinstance(item, list):
            for i in list(item):
                self.delete(i)
            return
        main_key = self._resolve_item_key(item)
        del self.__allItem[main_key]
        if main_key in self.__chosenItem:
            self.__chosenItem.remove(main_key)
        if main_key == self.__chosingItem:
            self.__chosingItem = None
    def getChosen(self, key=None):
        """
        获取被选项的值
        :param key: 键,或键的索引,或None表示获取所有被选项
        :return: 被选项的值列表
        """
        if key is None:
            return [self.__allItem[k] for k in self.__chosenItem]
        resolved_key = self._resolve_field_key(key)
        return [self.__allItem[k][resolved_key] for k in self.__chosenItem]
    def getAll(self, key=None):
        """
        获取所有项的值
        :param key: 键,或键的索引,或None表示获取所有项
        :return: 所有项的值列表
        """
        if key is None:
            return list(self.__allItem.values())
        resolved_key = self._resolve_field_key(key)
        return [v[resolved_key] for v in self.__allItem.values()]
    def getChosing(self):
        """获取当前正在选择的项的主键。"""
        return self.__chosingItem
    def setChosing(self, item):
        """设置当前正在选择的项的主键。"""
        main_key = self._resolve_item_key(item)
        self.__chosingItem = main_key
    def update(self, main_key, key, value):
        """更新指定项的字段；禁止修改主键字段。"""
        if main_key not in self.__allItem:
            self._raise_error(ValueError, f"项不存在: {main_key}")
        resolved_key = self._resolve_field_key(key)
        if resolved_key == self.__key[0]:
            self._raise_error(ValueError, "禁止通过 update 修改主键字段，请先删除并重新添加项")
        self.__allItem[main_key][resolved_key] = value
    def addItems(self,items:list[dict]):
        if not isinstance(items, (list, tuple)):
            self._raise_error(TypeError, "批量添加的数据必须是列表或元组")
        for i in items:
            self.addItem(i)
    def indexItem(self, index, key=None):
        """
        获取指定索引或主键的项的指定字段
        :param index: 项的索引或主键
        :param key: 字段名或字段索引
        :return: 指定项或字段值
        """
        main_key = self._resolve_item_key(index)
        if key is None:
            return self.__allItem[main_key]
        resolved_key = self._resolve_field_key(key)
        return self.__allItem[main_key][resolved_key]

class groups:
    """组类,用于管理一组项组"""
    def __init__(self):
        self.__now = ""
        self.__all = {}
    def __repr__(self):
        return f"<Groups count={len(self.__all)}>"
    def __call__(self, tag=None) -> items:
        if tag ==None:
            tag = "_"
        return self.__all[tag]
    def __getitem__(self,key) -> items|None:
        return self.__all.get(key)
    def addItems(self,i:items,tag=None):
        """
        添加项组到组
        :param i: 项组
        """
        if not isinstance(i, items):
            #raise ValueError("[E][Groups]添加的对象不是项组")
            return False
        if i.tag in self.__all:
            raise ValueError(f"[E][Groups]项组标签重复: {i.tag}")
        if tag == None:
            self.__all[i.tag] = i
        else:
            self.__all[tag] = i
    def getItems(self, tag):
        """
        获取指定标签的项组
        :param tag: 项组的标签
        :return: 指定标签的项组
        """
        return self.__all.get(tag,False)
    def changeNow(self,tag):
        if tag in self.__all:
            self.__now = tag