"""
ProxyJar
~~~~~~~~

ProxyJar is a library to acquire proxies, written in Python.

Basic Usage:
>>> import proxyjar
>>> proxies = proxyjar.acquireProxies(9)
>>> print(proxies)
{
    ...
    'IP:Port': {'protocol': 'value'},
    ...
}
>>> proxies = proxyjar.acquireProxies(9, sites='http://calculator.net', protocol='http', returnType=list)
>>> print(proxies)
{
    ...
    {
        'proxy': 'IP:Port',
        'protocol': 'http'
    }
    ...
}

[Full documentation](https://proxyjar.bakauser.xyz)
"""

from .body import acquireProxies
from .proxythreading import ProxyThread
from .base import random_user_agent
from .errors import (
    ProxyJarException,
    IPNotFound,
    ProxiesNotFound,
    InvalidURL,
    InvalidArguments,
    InvalidIPv4,
)
from .version import (
    __title__,
    __version__,
    __author__,
    __author_email__,
    __license__,
    __repository__,
    __url__,
    __description__,
    __epilog__,
)

__all__ = [
    "acquireProxies",
    "ProxyThread",
    "random_user_agent",
    "IPNotFound",
    "InvalidArguments",
    "InvalidIPv4",
    "InvalidURL",
    "ProxiesNotFound",
    "ProxyJarException",
]
