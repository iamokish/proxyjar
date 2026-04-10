from re import match
from .errors import InvalidArguments, InvalidURL, InvalidIPv4

URL_REGEX = r"https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)"
IP_REGEX = r"^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$"
PROTOCOLS = ["http", "https", "socks", "socks4", "socks5"]


class CustomDict(dict):
    """
    A Modified class of dict.
    """
    def count(self, valuekey) -> int:
        """
        A Method to get number of occurrence of a value in dict.

        Usage:
        >>> Test = CustomDict({'x': 'A', 'y': 'B', 'z': 'A'})
        >>> Test.count('A')
        2
        """
        count = 0
        for x in self.values():
            if x == valuekey:
                count += 1
        return count


def valid_ip(string: str) -> bool:
    """
    A Method to check if a string is an IPv4 addresses.

    Usage:
    >>> valid_ip('127.0.0.1')
    True
    """
    obj = match(IP_REGEX, string)
    if obj is None:
        return False
    else:
        for value in obj.groups():
            if int(value) > 255:
                return False
    return True


def areProtocols(lst: list | str) -> bool:
    """
    A Method to check if a string or list of strings is/are valid protocols.

    Usage:
    >>> areProtocols('https')
    True
    >>> areProtocols(['https', 'http'])
    True
    >>> areProtocols(['Mumbo', 'Jumbo', 'https'])
    False
    """
    if isinstance(lst, str) and lst in PROTOCOLS:
        return True
    elif isinstance(lst, list):
        for _ in lst:
            if _ not in PROTOCOLS:
                return False
        if len(lst) == len(set(lst)):
            if "socks" in lst and ("socks4" in lst or "socks5" in lst):
                raise ValueError("'socks' includes 'socks4' or 'socks5'")
        else:
            raise ValueError("duplicate protocol type found")
    else:
        return False
    return True


def areURLs(arg: list | str) -> bool:
    """
    A Method to to check if a string or list of strings is/are URLs.

    Usage:
    >>> areURLs('https://example.com')
    True
    >>> areURLs(['https://github.com', 'http://api.example.com'])
    True
    >>> areURLs(['example.com', 'https://github.com'])
    False
    """
    if isinstance(arg, str) and match(URL_REGEX, arg):
        return True
    elif isinstance(arg, list) and all(isinstance(ar, str) for ar in arg):
        for _ in arg:
            if match(URL_REGEX, _) is None:
                return False
    else:
        return False
    return True


def ArgsKwargsFilter(func):
    def filterer(*args, **kwargs):
        if len(args) >= 1 and len(args) <= 4:
            residue_arg = []
            ARG_Status = CustomDict({"maximum": True, "sites": True, "protocol": True, "returnType": True})
            for arg in args:
                if ARG_Status["maximum"] and isinstance(arg, int):
                    if "maximum" not in kwargs:
                        kwargs["maximum"] = arg
                        ARG_Status["maximum"] = False
                    else:
                        raise TypeError(f"{func.__name__}() got multiple values for argument 'maximum'")
                elif ARG_Status["returnType"] and arg in ["dict", "list", dict, list]:
                    if "returnType" not in kwargs:
                        kwargs["returnType"] = arg
                        ARG_Status["returnType"] = False
                    else:
                        raise TypeError(f"{func.__name__}() got multiple values for argument 'returnType'")
                elif ARG_Status["protocol"] and areProtocols(arg):
                    if "protocol" not in kwargs:
                        kwargs["protocol"] = arg if isinstance(arg, list) else [arg]
                        ARG_Status["protocol"] = False
                    else:
                        raise TypeError(f"{func.__name__}() got multiple values for argument 'protocol'")
                elif ARG_Status["sites"] and areURLs(arg):
                    if "sites" not in kwargs:
                        kwargs["sites"] = arg if isinstance(arg, list) else [arg]
                        ARG_Status["sites"] = False
                    elif not ARG_Status["sites"]:
                        raise TypeError(f"{func.__name__}() got multiple values for argument 'sites'")
                else:
                    residue_arg.append(arg)
            if len(args) != ARG_Status.count(False):
                ArgsErrorPrompt = [str(_) for _ in residue_arg]
                raise InvalidArguments(
                    "{fn}() got invalid argument{s} {residue}".format(
                        fn=func.__name__,
                        s="s" if len(ArgsErrorPrompt) > 1 else "",
                        residue=", ".join(ArgsErrorPrompt),
                    )
                )
        elif len(args) > 4:
            raise TypeError(
                f"{func.__name__}() takes from 0 to 4 positional arguments but {len(args)} were given"
            )

        if not isinstance(kwargs.get("verbose", True), bool):
            raise TypeError("'verbose' must be boolen type")

        if "maximum" in kwargs and kwargs["maximum"] is not None:
            if not isinstance(kwargs["maximum"], int):
                raise TypeError("'maximum' must be integer type")
            elif kwargs["maximum"] <= 0:
                raise ValueError("'maximum' must be a natural number")

        if "protocol" in kwargs and kwargs["protocol"] is not None:
            if isinstance(kwargs["protocol"], str):
                if kwargs["protocol"] in PROTOCOLS:
                    kwargs["protocol"] = [kwargs["protocol"]]
                else:
                    raise ValueError(f"'{kwargs['protocol']}' is not acceptable protocol")
            elif isinstance(kwargs["protocol"], list):
                if not areProtocols(kwargs["protocol"]):
                    raise ValueError(
                        "{invalid} not acceptable protocol(s)".format(
                            invalid=[_ for _ in kwargs["protocol"] if _ not in PROTOCOLS]
                        )
                    )
            else:
                raise TypeError("'protocol' must be string or list of string")

        if kwargs.get("schema", None):
            if kwargs.get("returnType", None) not in ["list", list]:
                raise ValueError("schema can only be used with list")
            else:
                kwargs["returnType"] = "list"
                if kwargs["schema"] not in ['no_schema', 'resquest']:
                    raise ValueError(f"{kwargs['schema']} is invalid schema")
        else:
            if "returnType" not in kwargs or kwargs["returnType"] is None:
                kwargs["returnType"] = "dict"
            elif not isinstance(kwargs["returnType"], (str, type)):
                raise TypeError("'returnType' must either be string or class")
            elif kwargs["returnType"] not in ["dict", "list", dict, list]:
                raise ValueError("'returnType' must be either 'dict' or 'list'")

        if "sites" not in kwargs or kwargs["sites"] is None:
            kwargs["sites"] = []
        else:
            if isinstance(kwargs["sites"], str):
                kwargs["sites"] = [kwargs["sites"]]
            if not isinstance(kwargs["sites"], list):
                raise TypeError("'sites' must be either string or list of url")
            elif len(kwargs["sites"]) > 3:
                raise TypeError(f"'sites' takes from 0 to 3 values but {len(kwargs['sites'])} were given")
            elif not areURLs(kwargs["sites"]):
                """poured my entire creativity here"""
                URLErrorPrompt = [_ for _ in kwargs["sites"] if not match(URL_REGEX, _)]
                raise InvalidURL(
                    "{site_} {eng[0]} not {eng[1]}valid url{eng[2]}".format(
                        site_=", ".join(URLErrorPrompt),
                        eng=("is", "a ", "") if len(URLErrorPrompt) <= 1 else ("are", "", "s")
                    )
                )

        if kwargs.get("maxTimeout", 3) not in range(1, 11, 1):
            if isinstance(kwargs["maxTimeout"], int):
                raise ValueError("'maxTimeout' must be integer from 1 to 10")
            else:
                raise TypeError("'maxTimeout' must be integer type")

        if not isinstance(kwargs.get("bottleneck", True), bool):
            raise TypeError("'bottleneck' must be boolen type")

        if "ipv4" in kwargs and kwargs["ipv4"] is not None:
            if isinstance(kwargs["ipv4"], str):
                if not valid_ip(kwargs["ipv4"]):
                    raise InvalidIPv4(f"'{kwargs['ipv4']}' is not a invalid IPv4 address")
            else:
                raise TypeError("'ipv4' must be string type")

        return func(**kwargs)

    # filterer.__stripped__ = func
    return filterer
