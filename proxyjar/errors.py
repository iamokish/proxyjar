class ProxyJarException(Exception):
    """Base Exception for ProxyJar Errors"""
    def __init__(self, message=None):
        super().__init__(message)


class IPNotFound(ProxyJarException):
    """Raised when ip address can't be found"""

    pass


class ProxiesNotFound(ProxyJarException):
    """Raised when ip address can't be found"""

    pass


class InvalidURL(ProxyJarException):
    """Raised when URL is invalid"""

    pass


class InvalidArguments(ProxyJarException):
    """Raised when flexible positional arguments are invalid"""

    pass


class InvalidIPv4(ProxyJarException):
    """Raised when IP is invalid"""

    pass
