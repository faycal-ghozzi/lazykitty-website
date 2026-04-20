from contextvars import ContextVar

_session_state = ContextVar("session_state", default=None)
_hook_cursor = ContextVar("hook_cursor", default=0)
_MISSING = object()


def begin_render():
    """
    Reset hook cursor at the start of a render.
    """
    _hook_cursor.set(0)


def _get_state_bucket():
    """
    Get or create the state bucket for the current session.
    """
    bucket = _session_state.get()
    if bucket is None:
        bucket = {}
        _session_state.set(bucket)
    return bucket


def state(initial_value):
    """
    React-like hook:
    - Uses an integer index per call in a render.
    - The order of calls in the page function defines identity.
    """
    index = _hook_cursor.get()
    _hook_cursor.set(index + 1)

    bucket = _get_state_bucket()

    if index not in bucket:
        bucket[index] = initial_value

    def signal(new_value=_MISSING):
        state_bucket = _get_state_bucket()

        if new_value is not _MISSING:
            state_bucket[index] = new_value

        return state_bucket[index]

    return signal


def init_session_state():
    """
    Called every WebSocket connection to give it its own state bucket.
    Returns a token so it can be reset on disconnect.
    """
    # New dict for this session
    return _session_state.set({})
    

def reset_session_state(token):
    """
    Reset session state when the WebSocket closes.
    """
    _session_state.reset(token)
