from .base import gethtml, printProgress
from .proxythreading import ProxyThread
from .errors import IPNotFound, ProxiesNotFound
from .filters import valid_ip


def isitin(keywords: list, lst: list) -> bool:
    for word in keywords:
        if word in lst:
            return True
    return False


def ProxyCollector(ipv4, protocol, verbose):
    SOURCES: dict[str, list] = {
        "HOST": ["https://ipinfo.io/json", None],
        "SITE1": ["https://free-proxy-list.net/", ["http", "https"]],
        "SITE2": [
            "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http"
            "&timeout=10000&country=all&ssl=yes&anonymity=elite&simplified=true",
            ["https"],
        ],
        "SITE3": [
            "https://api.proxyscrape.com/v2/?request=getproxies&protocol=http"
            "&timeout=10000&country=all&ssl=no&anonymity=elite&simplified=true",
            ["http"],
        ],
        "SITE4": [
            "https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks4"
            "&timeout=10000&country=all",
            ["socks", "socks4"],
        ],
        "SITE5": [
            "https://api.proxyscrape.com/v2/?request=getproxies&protocol=socks5"
            "&timeout=10000&country=all",
            ["socks", "socks5"],
        ],
    }

    Host_IP, Proxies, Errors = None, {}, []
    RawData, site_threads = {}, {}

    for src in SOURCES:
        if protocol is None or SOURCES[src][1] is None or isitin(protocol, SOURCES[src][1]):
            site_threads[src] = ProxyThread(target=gethtml, args=(SOURCES[src][0],), daemon=True)
            RawData[src] = None
            site_threads[src].start()

    while len(site_threads) != 0:
        for st in list(site_threads):
            if not site_threads[st].is_alive():
                RawData[st] = site_threads[st].result()
                site_threads.pop(st)

        if verbose:
            printProgress(
                itrn=len(RawData) - len(site_threads),
                total=len(RawData),
                prompt="Fetching Proxies : ",
            )

    if type(RawData["HOST"]) is str:
        Host_IP = RawData["HOST"].replace(" ", "").replace("\n", "").split(':"')[1].split('"')[0]
    else:
        Host_IP = "No IP Found!"

    if not valid_ip(Host_IP) and ipv4:
        Host_IP = ipv4
    elif not valid_ip(Host_IP):
        raise IPNotFound("Unable to determine host's IPv4")

    if protocol is None or "http" in protocol or "https" in protocol:
        if isinstance(RawData["SITE1"], list):
            Errors.append(RawData["SITE1"])
        else:
            RawData["SITE1"] = RawData["SITE1"].replace(" ", "")
            RawData["SITE1"] = (
                RawData["SITE1"]
                .replace("\n", "")
                .split("</thead><tbody><tr>")[1]
                .replace('class="hm"', "")
                .replace('tdclass="hx"', "https")
                .split("</tr></tbody></table></div></div>")[0]
                .replace("</tr><tr>", "\n")
                .replace("<td>", "")
                .split("<tdtitle")[0]
                .split("\n")
            )
            for line in RawData["SITE1"]:
                if "eliteproxy" in line:
                    temp = line.split("</td>")
                    if protocol is None or ("http" in protocol and "https" in protocol):
                        if "<https>no" in line:
                            Proxies[(temp[0] + ":" + temp[1])] = {"protocol": "http"}
                        else:
                            Proxies[(temp[0] + ":" + temp[1])] = {"protocol": "https"}
                    elif "http" in protocol or "https" in protocol:
                        ssl_cond = "<https>no" if "http" in protocol else "<https>yes"
                        ssl_v = "http" if ssl_cond == "<https>no" else "https"
                        if ssl_cond in line:
                            Proxies[(temp[0] + ":" + temp[1])] = {
                                "protocol": ssl_v
                            }

    if protocol is None or "https" in protocol:
        if isinstance(RawData["SITE2"], list):
            Errors.append(RawData["SITE2"])
        else:
            RawData["SITE2"] = RawData["SITE2"].replace("\r", "").split("\n")
            for proxy in RawData["SITE2"]:
                if len(proxy) >= 9 and proxy not in Proxies:
                    Proxies[proxy.strip()] = {"protocol": "https"}

    if protocol is None or "http" in protocol:
        if isinstance(RawData["SITE3"], list):
            Errors.append(RawData["SITE3"])
        else:
            RawData["SITE3"] = RawData["SITE3"].replace("\r", "").split("\n")
            for proxy in RawData["SITE3"]:
                if len(proxy) >= 9 and proxy not in Proxies:
                    Proxies[proxy.strip()] = {"protocol": "http"}

    if protocol is None or "socks" in protocol or "socks4" in protocol:
        if isinstance(RawData["SITE4"], list):
            Errors.append(RawData["SITE4"])
        else:
            RawData["SITE4"] = RawData["SITE4"].replace("\r", "").split("\n")
            for proxy in RawData["SITE4"]:
                if len(proxy) >= 9 and proxy not in Proxies:
                    Proxies[proxy.strip()] = {"protocol": "socks4"}

    if protocol is None or "socks" in protocol or "socks5" in protocol:
        if isinstance(RawData["SITE5"], list):
            Errors.append(RawData["SITE5"])
        else:
            RawData["SITE5"] = RawData["SITE5"].replace("\r", "").split("\n")
            for proxy in RawData["SITE5"]:
                if len(proxy) >= 9 and proxy not in Proxies:
                    Proxies[proxy.strip()] = {"protocol": "socks5"}

    if len(Errors) == len(SOURCES) - 1:
        raise ProxiesNotFound("Unable to fetch any proxies from sources")

    return Host_IP, Proxies, Errors
