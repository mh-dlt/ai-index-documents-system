from collections.abc import Callable
from typing import Any

from faststream import Depends as _Depends

Depends: Callable[..., Any] = lambda: None
inject: Callable[..., Any] = lambda func: func


Depends: Callable[..., Any] = _Depends
