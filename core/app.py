from . import get,data,downloader,log
from .action import action
import time
#from functools import wraps
logger = log.log.logger("activity")
class activity:
    def __init__(self,uio,udata:data.UData,ig:data.groups):
        """activity class
        """
        self.uio = uio(self)
        self.udata = udata
        self.itemGroups = ig
        self.geter = get.get(udata.getConfig())
        self.downloader = downloader.dlThreads(self)
        self.action = action(self)
        self.uio.start()
        self.status = "running"
        self.event = []
        self.loop()
    def loop(self):
        while self.status == "running":
            for e in self.event:
                try:
                    self.doTask(e)
                    self.event.remove(e)
                except Exception as e:
                    logger.error(f"任务失败:{e}") 
            time.sleep(0.01)
            #self.uim.loop()
    def doTask(self, task:dict):
        try:
            if task['id'] in self.action.meta:
                self.action.meta[task['id']]["f"](task.get("p",{}))
            else:
                logger.error(f"未知任务:{task['id']}")
        except Exception as e:
            logger.error(f"任务执行失败:{task['id']},错误:{e}")
    def addTask(self, task:str,p:dict={}):
        self.event.append({"id":task,"p":p})

    
