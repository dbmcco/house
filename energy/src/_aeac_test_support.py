"""Shared AEAC test support (lifted 2026-12-24, roborev 14949/14956).

One copy of the require_aeac import guard, replacing the seven
per-file duplicates flagged in the post-gate roborev reviews. The
guard probes importlib.util.find_spec first, so the missing-contract
AssertionError fires only when the aeac submodule genuinely does not
exist; any other ImportError (for example a broken import inside an
implemented module) propagates unwrapped and surfaces as the real
error instead of being masked as tests-first noise.
"""


def require_aeac(submodule):
    """Import aeac.<submodule> or fail with the missing-contract message."""
    import importlib
    import importlib.util

    full_name = "aeac." + submodule
    try:
        spec = importlib.util.find_spec(full_name)
    except ImportError:
        spec = None
    if spec is None:
        raise AssertionError(
            "AEAC contract missing: aeac.%s is not implemented yet. "
            "This failure is expected before the implementation "
            "lands (tests-first)." % submodule
        )
    return importlib.import_module(full_name)
