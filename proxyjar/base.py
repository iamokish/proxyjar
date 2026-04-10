import sys as _sys
from requests import get as GET
from time import time as ts_now, strftime
from .proxythreading import ProxyThread


def show_traceback(flag: bool = True):
    NormalExceptHook = _sys.excepthook

    def decorator(func):
        def wrapper(*args, **kwargs):
            def CustomExceptHook(exctype, value, traceback):
                if flag:
                    NormalExceptHook(exctype, value, traceback)
                else:
                    _sys.stderr.write(f"{exctype.__name__}: {value}")

            _sys.excepthook = CustomExceptHook
            ExeFunc = func(*args, **kwargs)
            _sys.excepthook = NormalExceptHook
            return ExeFunc

        return wrapper

    return decorator


def _sleep(duration: float | int) -> None:
    try:
        end_TS = ts_now() + duration
        while ts_now() < end_TS:
            pass
    except Exception:
        pass


def random_user_agent() -> str:
    uagents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_4) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Safari/605.1.15",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_11_2) AppleWebKit/601.3.9 (KHTML, like Gecko) Version/9.0.2 Safari/601.3.9",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_11_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/11.1 Safari/605.1.15",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_11_6) AppleWebKit/604.1.38 (KHTML, like Gecko) Version/11.0 Safari/604.1.38",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_11_6) AppleWebKit/604.4.7 (KHTML, like Gecko) Version/11.0.2 Safari/604.4.7",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_11_6) AppleWebKit/604.5.6 (KHTML, like Gecko) Version/11.0.3 Safari/604.5.6",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 11_0_2) AppleWebKit/603.1.13 (KHTML, like Gecko) Version/11.0.2 Safari/603.1.13",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_14_3) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/11.1.1 Safari/605.1.15",
    ]
    try:
        return uagents[(int(ts_now() * 10000) % 10)]
    except Exception:
        return uagents[0]


def RequestProxySchema(proxy: dict) -> dict:
    if proxy['protocol'] == 'http':
        return (
            {'http': f"http://{proxy['proxy']}"}
        )
    elif proxy['protocol'] == 'https':
        return (
            {
                'http': f"http://{proxy['proxy']}",
                'https': f"https://{proxy['proxy']}"
            }
        )
    else:
        return (
            {
                'http': f"{proxy['protocol']}://{proxy['proxy']}",
                'https': f"{proxy['protocol']}://{proxy['proxy']}"
            }
        )


def gethtml(url: str) -> str | list:
    tries = 0
    yikes = None
    while True:
        resp_value = ""
        resp_status_code = 0
        try:
            response = GET(url=url, headers={"User-Agent": random_user_agent()}, timeout=10)
            resp_value = response.text
            resp_status_code = response.status_code
        except Exception as error:
            yikes = error
        if resp_status_code == 200:
            break
        elif tries >= 6:
            return [yikes, url]
        else:
            tries = tries + 1
            _sleep(5)
    return resp_value


def filterProxy(host_ip: str, proxy: dict, testsites: list, maxTimeout: int) -> bool | None:
    resp, resp_codes = None, []
    GET_kwargs = {
        'timeout': maxTimeout,
        'proxies': proxy
    }
    try:
        resp = GET(
            url="http://ipinfo.io/json",
            headers={"User-Agent": random_user_agent()},
            **GET_kwargs
        )
        resp_codes.append(resp.status_code)
        for testsite in testsites:
            _sleep(1)
            subresp = GET(
                url=testsite,
                headers={"User-Agent": random_user_agent()},
                **GET_kwargs
            )
            resp_codes.append(subresp.status_code)
    except Exception:
        return False
    try:
        ip = (resp.json())["ip"]
        if host_ip != ip and all(code == 200 for code in resp_codes) and len(ip) > 8:
            return True
    except Exception:
        return False


def printProgress(itrn=0, total=100, prompt=""):
    percent = "{0:.1f}".format((itrn / total) * 100)
    print(f"\r{prompt}{percent}% ", end="\r", flush=True)


def ReturnValueFilter(dictionary: dict, returnType: str | type | None, schema: str) -> dict[str, dict[str, str]] | list[dict[str, str]]:
    def SchemaFilter(dictionary: dict, schema: str) -> list:
        schemedList: list = []
        match schema.lower():
            case 'requests':
                for kv in dictionary:
                    schemedList.append(RequestProxySchema(kv))

            case 'no_schema':
                return [{"proxy": proxy, "protocol": dictionary[proxy]["protocol"]} for proxy in dictionary]

            case _:
                raise ValueError(f"'{schema}' is not valid schema")
        return schemedList

    if returnType in ['dict', dict, None]:
        return dictionary
    elif returnType in ['list', list]:
        return SchemaFilter(dictionary, schema)
    else:
        raise ValueError("'returnType' must be either 'dict' or 'list'")


def no_ofThreads(now: int, total: int, maxLimit: int | None, done: int, activeThreads: int, bottleneck: bool) -> int:
    def ABS(integer: int) -> int:
        return integer if integer > 0 else 0

    def modulos(dividend: int, divisior: int) -> int:
        return (dividend % divisior) if divisior != 0 else 0

    if bottleneck:
        if maxLimit == done:
            return 0
        return (modulos((total - now), ABS(10 - activeThreads)) if (total - now) < 10 else ABS(10 - activeThreads))

    if maxLimit is None or (maxLimit - done) >= 10:
        return (modulos((total - now), ABS(100 - activeThreads)) if (total - now) < 100 else ABS(100 - activeThreads))
    else:
        _ = (maxLimit - done) * 10
        return (modulos((total - now), ABS(_ - activeThreads)) if (total - now) < _ else ABS(_ - activeThreads))


def validate(proxies: dict, HostIP: str | None, sites, maximum: int | None, maxTimeout: int, verbose: bool, bottleneck: bool) -> dict:
    if len(proxies) == 0:
        return {}
    ValidProxies, RawProxies = {}, list(proxies.keys())
    count, no_of_proxies = 0, len(proxies)

    if verbose:
        printProgress(prompt="Filtering Proxies : ")

    threads = []
    while count < no_of_proxies or len(threads) != 0:
        if len(ValidProxies) == maximum:
            break
        for _ in range(0, no_ofThreads(count, no_of_proxies, maximum, len(ValidProxies), len(threads), bottleneck), 1):
            threads.append(
                ProxyThread(
                    target=filterProxy,
                    args=(
                        HostIP,
                        RequestProxySchema({"proxy": RawProxies[count], "protocol": proxies[RawProxies[count]]["protocol"]}),
                        sites,
                        maxTimeout,
                    ),
                    name=RawProxies[count],
                    daemon=True,
                )
            )
            threads[-1].start()
            count += 1

        for thread in threads:
            if len(ValidProxies) == maximum:
                break
            if not thread.is_alive():
                if thread.result():
                    ValidProxies[thread.name] = proxies[thread.name]
                    threads.remove(thread)
                else:
                    threads.remove(thread)

                if verbose:
                    printProgress(
                        itrn=((count - len(threads)) if maximum is None else len(ValidProxies)),
                        total=(no_of_proxies if maximum is None or maximum > no_of_proxies else maximum),
                        prompt="Filtering Proxies : ",
                    )

    if verbose:
        print(" " * 30, end="\r", flush=True)
    return ValidProxies


def OutputHandle(Proxies, returnTYPE) -> str:
    """
    A Method to handle the Output Type. It returns a String.

    *Proxies* must be dict.

    *returnTYPE* must be string. Options: tabular, less, dict, list.

    'dict' and 'list' follow json syntax.
    """
    if len(Proxies) == 0:
        return "No Proxies Found!"
    match returnTYPE:
        case "tabular":
            outdump = [f'{"IP:Port":^21}{" "*8}Protocol\n{"-"*(39)}']
            for proxy in Proxies:
                outdump.append(f'{proxy:<21}{" "*9}{Proxies[proxy]["protocol"]}')
            return "\n".join(outdump)
        case "less":
            outdump = []
            for proxy in Proxies:
                outdump.append(f'{Proxies[proxy]["protocol"]}://{proxy}')
            return "\n".join(outdump)
        case "dict":
            outdump = []
            for proxy in Proxies:
                outdump.append('"' + proxy + '": {"protocol": "' + Proxies[proxy]["protocol"] + '"}')
            return "{" + ", ".join(outdump) + "}"
        case "list":
            outdump = []
            for proxy in Proxies:
                outdump.append('{"proxy": "' + proxy + '", "protocol": "' + Proxies[proxy]["protocol"] + '"}')
            return "[" + ", ".join(outdump) + "]"
        case _:
            raise TypeError("'returnType' is invalid")


def writetofile(filename: str, output: str) -> None:
    """
    A Method that writes to a file.

    *filename* must be string. It supports [strftime](https://strftime.org/) formatting.

    *output* will be written to file. It must be string.
    >>> Usage:
    >>> writetofile('TestFile_%H%M%S.txt', 'Hello World')
    """

    FILENAME = strftime(filename)
    print(f"Writing to {FILENAME}...", end="\r", flush=True)
    try:
        with open(FILENAME, "w", encoding="utf-8") as stof:
            stof.write(output)
        print(f'Successfully written to "{FILENAME}".', flush=True)
    except Exception as yikes:
        raise type(yikes)(f'Unable to write to "{FILENAME}"')
