from threading import Thread


class ProxyThread(Thread):
    """
    A Modified class that represents a thread of control.
    """
    def __init__(self, group=None, target=None, name=None, args=(), kwargs={}, daemon=None):
        """
        This constructor should always be called with keyword arguments. Arguments are:

        `target` is the callable object.

        `name` is the thread name.

        `args` is the argument tuple for the target invocation. Defaults to ().

        `kwargs` is a dictionary of keyword arguments for the target invocation. Defaults to {}.

        `daemon` is a background thread that and is not expected to complete its execution before the program exits. Takes boolean value.

        *method*: `result` to receive value returned by the called object.

        >>> Usage:
        >>> SampleThread = ProxyThread(target=funtion, arg=(x, y), name='thread1', daemon=True)
        >>> SampleThread.start()
        >>> SampleThread.is_alive()
        True
        >>> output = SampleThread.result()
        >>> SampleThread.is_alive()
        False
        """
        Thread.__init__(self, group, target, name, args, kwargs)
        self._return = None
        if daemon is None:
            self._daemonic = False
        else:
            self._daemonic = daemon
        self._target = target
        self._args = args
        self._kwargs = kwargs

    def run(self):
        if self._target is not None:
            self._return = self._target(*self._args, **self._kwargs)

    def result(self, *args):
        """
        To get the result returned by thread. It will wait until the thread terminates.
        """
        Thread.join(self, *args)
        return self._return
