import typing

FILE = 0
IOBJ = 1
#NUIOBJ = 2

class logPool:
    INFO = "I"
    WARNING = "W"
    ERROR = "E"
    def __init__(self, app: str):
        self.app = app
        self.logs: list[str] = []
        self.outBuffers: list[dict[str, typing.Any]] = []
    def log(self, level: str, part: str, message: str):
        header = "[{}][{}][{}]".format(self.app, part, level)
        lines = message.splitlines() or [""]
        if len(lines) == 1:
            formatted = header + lines[0]
        else:
            formatted_lines = [header + lines[0]]
            formatted_lines.extend(
                ("├" if index < len(lines) - 1 else "└") + line
                for index, line in enumerate(lines[1:], start=1)
            )
            formatted = "\n".join(formatted_lines)
        self.logs.append(formatted)
        self.flush(len(self.logs) - 1)
    def _write(self, buffer: dict[str, typing.Any], message: str):
        type_ = buffer["type"]
        obj = buffer["obj"]
        fallback = buffer["fallback"]
        if type_ == FILE:
            if obj is None:
                obj = open(buffer["name"], "a", encoding="utf-8")
                buffer["obj"] = obj
            obj.write(message + "\n")
        elif type_ == IOBJ and obj is not None:
            obj.write(message + "\n")
        if fallback:
            fallback()
    def _closeOutBuffers(self):
        for buffer in self.outBuffers:
            if buffer["type"] == FILE and buffer["obj"] is not None:
                buffer["obj"].close()
        self.outBuffers = []
    def _reset(self, app: str):
        self._closeOutBuffers()
        self.app = app
        self.logs = []
    def addOutBuffer(
        self,
        name: str,
        type: int,
        obj: typing.TextIO | None = None,
        fallback: typing.Callable[[], None] | None = None
    ):
        if type == FILE:
            obj = open(name, "a", encoding="utf-8")
        buffer = {"name": name, "type": type, "obj": obj, "fallback": fallback}
        self.outBuffers.append(buffer)
        # 补写历史日志
        for log_message in self.logs:
            self._write(buffer, log_message)
    def removeOutBuffer(self, name: str):
        remaining: list[dict[str, typing.Any]] = []
        for buffer in self.outBuffers:
            if buffer["name"] == name:
                if buffer["type"] == FILE and buffer["obj"] is not None:
                    buffer["obj"].close()
            else:
                remaining.append(buffer)
        self.outBuffers = remaining
    def flush(self, index: int):
        for buffer in self.outBuffers:
            self._write(buffer, self.logs[index])
    def logger(self, part: str) -> "logger":
        return logger(self, part)

class logger:
    def __init__(self, pool: logPool, part: str):
        self.pool = pool
        self.part = part
    def info(self, message: str):
        self.pool.log(logPool.INFO, self.part, message)
    def warning(self, message: str):
        self.pool.log(logPool.WARNING, self.part, message)
    def error(self, message: str):
        self.pool.log(logPool.ERROR, self.part, message)

log = logPool("")

def setGlobalLogPool(app: str) -> logPool:
    global log
    log._reset(app)
    return log