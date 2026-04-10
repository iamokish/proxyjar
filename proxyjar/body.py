from .filters import ArgsKwargsFilter
from .collector import ProxyCollector
from .cliparse import get_args
from .base import validate, OutputHandle, writetofile, show_traceback, ReturnValueFilter


@ArgsKwargsFilter
def acquireProxies(
    *args,
    maximum: int | None = None,
    sites: str | list[str] | None = None,
    protocol: str | list[str] | None = None,
    returnType: str | type | None = None,
    maxTimeout: int = 3,
    verbose: bool = False,
    bottleneck: bool = False,
    ipv4: str | None = None,
    schema: str = 'no_schema',
) -> dict[str, dict[str, str]] | list[dict[str, str]]:
    """A method to acquire proxies.

    All parameters are Optional.
    :param int maximum: `maximum` number of proxies.
    :param str | list[str] sites: `sites` to connect with proxies.
    :param protocol str | list[str]: `protocol` for proxies.
    :param returnType str | type: `returnType` for this method. dict (default) or list.
    :param maxTimeout int: `maxTimeout` for each proxy. Can be 1-10. Default : 3 seconds.
    :param verbose bool: `verbose`: Display progress and information.
    :param bottleneck bool: `bottleneck`: Limit number of threads.
    :param ipv4 str: `ipv4` is host ipv4. Used for fail-safe.
    :return: proxies
    :rtype: dict[str, dict[str, str]] | list[dict[str, str]]
    :raises ValueError: if parameter values are invalid
    :raises TypeError: if parameters are invalid
    :raises IPNotFound: if Host IP is not determined
    :raises ProxiesNotFound: if unable to fetch any proxies from sources
    :raises InvalidURL: if sites is invalid url
    :raises InvalidArguments: if flexible positional param is invalid
    :raises InvalidIPv4: if ipv4 is not a valid ipv4 address

    This Method accepts upto 4 flexible positional parameter:

    `maximum`, `sites`, `protocol` and `returnType` in any order.
    """

    hostip, proxies, errors = ProxyCollector(ipv4, protocol, verbose)
    if verbose and errors:
        print(errors, flush=True)
    ValidProxies: dict = validate(
        proxies,
        hostip,
        sites,
        maximum,
        maxTimeout,
        verbose,
        bottleneck,
    )
    return ReturnValueFilter(ValidProxies, returnType, schema)


@show_traceback(True)
def main():
    args = get_args()  # Get instructions from cli
    try:
        validProxies = acquireProxies(
            maximum=args.maximum,
            sites=args.sites,
            protocol=args.protocol,
            maxTimeout=args.maxTimeout,
            verbose=args.verbose,
            bottleneck=args.bottleneck,
        )
    except KeyboardInterrupt:
        if args.verbose:
            print('\r', end='')
        raise SystemExit('Process cancelled by user.')
    except Exception as e:
        raise e
    outdump = OutputHandle(validProxies, args.returntype)  # Get Desired Output Type
    if args.filename:
        writetofile(args.filename, outdump)
    else:
        print(outdump)
