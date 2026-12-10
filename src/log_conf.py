import logger_obj
from __builtins__ import quick_print, string
from stdlib_patch import lcomp

_LEVEL_NAMES = {'CRITICAL': 50, 'FATAL': 50, 'ERROR': 40, 'WARN': 30, 'WARNING': 30, 'INFO': 20, 'DEBUG': 10, 'NOTSET': 0}


_internal_logger = quick_print
_use_stdlib = False

MAIN_LOGGER = "TFWR"
def _getLevelNamesMapping():
    return _LEVEL_NAMES
getLevelNamesMapping = _getLevelNamesMapping

_LEVEL_REVMAP = {}
for k in _LEVEL_NAMES:
    if _LEVEL_NAMES[k] not in _LEVEL_REVMAP:
        _LEVEL_REVMAP[_LEVEL_NAMES[k]] = k 

__all__ = ["LOGGER", "LOGGER_NAME", "add_level_name", "setup_logging"]
LOGGER_NAME  = MAIN_LOGGER
LOG_LEVEL = getLevelNamesMapping()["INFO"]

def _getLogger(name:str = MAIN_LOGGER):
    return logger_obj

getLogger = _getLogger

def setup_logging(name: string | None = None):
    logger = getLogger(name or LOGGER_NAME)
    logger.setLevel(LOG_LEVEL)

    return logger

def add_level_name(level: int, name: string):
    # TODO check for clash
    if _use_stdlib:
        addLevelName(level, name)  # noqa: F821  # pyright: ignore[reportUndefinedVariable]
    if level in _LEVEL_NAMES.values():
        55/0
    _LEVEL_NAMES[name] = level



def use_stdlib(use: bool = True):
    global _use_stdlib
    global getLevelNamesMapping
    global getLogger
    global LOGGER_NAME
    global LOG_LEVEL
    _use_stdlib = use
    
    if use:
        from logging import getLevelNamesMapping, getLogger, addLevelName  # noqa: I001
        from os import getenv
        
        from stdlib_log_conf import basicConfig
        def condition(v):
            return v[0] not in getLevelNamesMapping()
        for name, level in lcomp(None, _LEVEL_NAMES.items(), condition):
            addLevelName(level, name)
        LOGGER_NAME = getenv("LOGGER_NAME", LOGGER_NAME)
        print(getenv("LOG_LEVEL", _LEVEL_REVMAP[LOG_LEVEL]))
        LOG_LEVEL = getLevelNamesMapping()[getenv("LOG_LEVEL", _LEVEL_REVMAP[LOG_LEVEL]).upper()]
        
        basicConfig(LOG_LEVEL)
    else:
        getLevelNamesMapping = _getLevelNamesMapping
        getLogger = _getLogger

    