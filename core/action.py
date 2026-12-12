from typing import TYPE_CHECKING
from . import data, log
import re

logger = log.log.logger("Action")

if TYPE_CHECKING:
    from app import activity as ActivityType
    from gui import uio as UIOType

class actionError(Exception):
    def __init__(self, message):
        super().__init__(message)

class action:
    def __init__(self,activity:"ActivityType"): 
        self.activity = activity
        self.uio:"UIOType" = activity.uio
        self.udata:data.UData = activity.udata
        self.ig:data.groups = activity.itemGroups
        self.geter = activity.geter
        self.meta = {"exit":{"desc":"退出程序","f":self.exit},"gvbh":{"desc":"推荐","f":self.getVideoByH},
            "test":{"desc":"测试功能","f":self.test},"gvbi":{"desc":"getVideoByBvid","f":self.getVideoByBvid},
            "info":{"desc":"显示信息","f":self.showInfo},"seav":{"desc":"搜索视频","f":self.searchVideo}}
    def test(self,p):
        ig = self.ig()
        if ig is None:
            logger.error("没有项组")
            raise actionError("没有项组")
        ta = self.geter.Vrecommend()
        if ta is None:
            logger.error("获取推荐视频失败")
            raise actionError("获取推荐视频失败")
        for i in ta:
            logger.info(f"正在添加第{i}个视频")
            ig.addItem(i)
        self.uio.Wmain.updateList()
    def exit(self,p):
        self.activity.status = "exit"
    def getVideoByBvid(self,p):
        text = str(p.get("bvid", "")).strip()
        match = re.search(r"BV[0-9A-Za-z]{10}", text)
        if match is None:
            logger.warning(f"无效的bvid: {text}")
            raise actionError("无效的bvid")

        bvid = match.group(0)
        vi = self.geter.videoInfo(bvid)
        if vi is None:
            logger.warning(f"获取视频信息失败，bvid: {bvid}")
            raise actionError("获取视频信息失败")

        ig = self.ig()
        if ig is None:
            logger.warning("没有项组")
            raise actionError("没有项组")
        ig.addItem({
            "bvid": bvid,
            "title": vi['title'],
            "desc": vi['desc'],
            "pic": vi['pic'],
            "upname": vi['owner'],
            "upid": vi['upid']
        })
        self.uio.Wmain.updateList()
    def getVideoByH(self,p):
        ta = self.geter.Vrecommend(p.get("ps",10))
        if ta is None:
            logger.warning("获取推荐视频失败")
            raise actionError("获取推荐视频失败")
        ig = self.ig()
        if ig is None:
            logger.warning("没有项组")
            raise actionError("没有项组")
        for i in ta:
            ig.addItem(i)
        self.uio.Wmain.updateList()
    def showInfo(self,p):
        self.uio.Wmain.ui.info.clear()
        self.ig().setChosing(p['key'])
        r = self.ig().indexItem(p['key'])
        if r == None:
            logger.warning(f"没有找到bvid:{p['key']}的项")
            raise actionError(f"没有找到bvid:{p['key']}的项")
        #self.uio.Wmain.ui.info.addItems([f""])
        self.uio.Wmain.ui.info.addItem(f"标题:{r['title']}")
        self.uio.Wmain.ui.info.addItem(f"作者:{r['upname']}(作者ID:{r['upid']})")
        #self.ui.info.addItem(str(api.get_Vtag(self.Vitems.chosingVi,headers=self.config.headers)))
        #self.uio.Wmain.ui.info.addItem(f"简介:{r['desc']}")
        #self.uio.Wmain.ui.info.addItem(f"时长:{r['duration']}|观看次数:{r['view']}")
        self.uio.Wmain.ui.info.addItem(f"bvid:{p['key']}")
        self.uio.Wmain.showpic(self.ig().indexItem(p['key'],"pic"))
    def searchVideo(self,p):
        keyword = p.get("keyword")
        if keyword is None:
            logger.warning("没有输入搜索关键字")
            raise actionError("没有输入搜索关键字")
        r = self.geter.search(keyword, p.get("pn",1))
        if r is None:
            logger.warning("搜索失败")
            raise actionError("搜索失败")
        ig = self.ig()
        if ig is None:
            logger.warning("没有项组")
            raise actionError("没有项组")
        ig.addItems(r)
        self.uio.Wmain.updateList()