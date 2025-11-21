import builtins
import os


def from_environ(__default=..., /, *, name, type=None):
    if type:
        cast = type
    elif __default is ...:
        cast = str
    else:
        cast = builtins.type(__default)
    try:
        return cast(os.environ[name])
    except KeyError:
        if __default is ...:
            raise
    return __default
