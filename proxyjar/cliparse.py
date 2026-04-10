import argparse as _argparse
import sys as _sys
from .version import (
    __epilog__,
    __repository__,
    __title__,
    __version__,
)


class PrintVersionAction(_argparse.Action):
    def __call__(self, *args, **kwargs):
        print(f"{__title__} v{__version__} ({__repository__})")
        print("Python Version: {0[0]}.{0[1]}.{0[2]}".format(_sys.version_info))
        _sys.exit(0)


class CustomHelpFormatter(_argparse.RawTextHelpFormatter):
    def add_usage(self, usage, actions, groups, prefix="Usage: "):
        return super(CustomHelpFormatter, self).add_usage(
            usage, actions, groups, prefix
        )

    def _format_args(self, action, default_metavar):
        get_metavar = self._metavar_formatter(action, default_metavar)
        if action.nargs is None:
            result = "%s" % get_metavar(1)
        elif action.nargs == _argparse.OPTIONAL:
            result = "[%s]" % get_metavar(1)
        elif action.nargs == _argparse.ZERO_OR_MORE:
            metavar = get_metavar(1)
            if len(metavar) == 2:
                result = "[%s [%s ...]]" % metavar
            else:
                result = "[%s]" % metavar
        elif action.nargs == _argparse.ONE_OR_MORE:
            result = "%s" % get_metavar(1)
        elif action.nargs == _argparse.REMAINDER:
            result = "..."
        elif action.nargs == _argparse.PARSER:
            result = "%s ..." % get_metavar(1)
        elif action.nargs == _argparse.SUPPRESS:
            result = ""
        else:
            try:
                formats = ["%s" for _ in range(action.nargs)]  # type: ignore
            except TypeError:
                raise ValueError("invalid nargs value") from None
            result = " ".join(formats) % get_metavar(action.nargs)  # type: ignore
        return result


def _ERR(message=None, status=1):
    if message:
        _sys.stderr.write(message)
    _sys.exit(status)


def _protocol_type(lst: list) -> None:
    if lst is not None and len(lst) == len(set(lst)):
        if "socks" in lst and ("socks4" in lst or "socks5" in lst):
            _ERR("Error: argument -p: 'socks' includes 'socks4' and 'socks5'")
    elif lst is not None:
        _ERR("Error: argument -p: duplicate protocol type found")


class ArgumentsParser(_argparse.ArgumentParser):
    def __init__(self, *args, **kwargs) -> None:
        super(ArgumentsParser, self).__init__(*args, **kwargs)
        self.formatter_class = CustomHelpFormatter
        self.exit_on_error = True
        self._positionals.title = "Positional Arguments"
        self._optionals.title = "Options"
        self.prog = __title__
        self.description = (
            "Description:"
            "\nA Command-line tool to acquire proxies, written in Python."
        )
        self.epilog = __epilog__

    def error(self, message):
        self.exit(2, f"Error: {message}\n")


def get_args() -> _argparse.Namespace:
    if len(_sys.argv) == 1:
        return _argparse.Namespace(
            sites=None,
            maximum=None,
            maxTimeout=3,
            bottleneck=False,
            protocol=None,
            ipv4=None,
            verbose=True,
            returntype="tabular",
            filename=None,
        )
    parser = ArgumentsParser(add_help=False)
    parser.add_argument(
        dest="sites",
        metavar="URLs",
        help="URL(s) of sites, for request attempts. (Optional)",
        type=str,
        default=None,
        nargs=_argparse.ZERO_OR_MORE,
    )
    parser.add_argument(
        "-h",
        "--help",
        help="Display information, options and usage.",
        default=_argparse.SUPPRESS,
        action="help",
    )
    parser.add_argument(
        "-V",
        "--version",
        help="Display proxyjar version.",
        action=PrintVersionAction,
        nargs=0,
    )
    parser.add_argument(
        "-v",
        "--verbose",
        help="Display progess and information.",
        default=False,
        action="store_true",
    )
    parser.add_argument(
        "-n",
        dest="maximum",
        metavar="COUNT",
        help="Maximum number of proxies to fetch.",
        type=int,
        default=None,
    )
    parser.add_argument(
        "-t",
        dest="maxTimeout",
        metavar="MAXTIMEOUT",
        help=(
            "Maximum response time in seconds for each proxy."
            "\nRange: [1, 10]; Default: 3 seconds."
        ),
        type=int,
        default=3,
    )
    parser.add_argument(
        "-f",
        dest="filename",
        metavar="FILENAME",
        help=(
            "Redirect standard output to file."
            "\nFilename supports strftime formatting."
        ),
        type=str,
        default=None,
    )
    parser.add_argument(
        "-r",
        dest="returntype",
        metavar="TYPE",
        help=(
            "Type of output formatting."
            "\nOptions: tabular (default), list, dict, less."
            "\nlist & dict follow JSON syntax."
        ),
        default="tabular",
        type=lambda s: s.lower(),
        choices=["tabular", "list", "dict", "less"],
    )
    parser.add_argument(
        "--bottleneck",
        dest="bottleneck",
        help=(
            "Bottleneck process, limiting the number of threads."
            "\nUse it for slow devices or network."
        ),
        default=False,
        action="store_true",
    )
    parser.add_argument(
        "-p",
        dest="protocol",
        metavar="PROTOCOLS",
        help=(
            "Types of proxies to fetch."
            "\nOptions: http, https, socks (socks4, socks5)"
            "\nDefault: all."
        ),
        type=lambda s: s.lower(),
        default=None,
        choices=["http", "https", "socks", "socks4", "socks5"],
        nargs=_argparse.ONE_OR_MORE,
    )
    parser.add_argument(
        "--ip",
        dest="ipv4",
        metavar="IPv4",
        help="Use it when prompted to.",
        type=str,
        default=None,
    )
    args = parser.parse_args(_sys.argv[1:])
    _protocol_type(args.protocol)
    return args
