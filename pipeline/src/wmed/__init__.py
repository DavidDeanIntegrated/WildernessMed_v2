__version__ = "0.1.0"

# Cycle 013: the engineering-offline guards are installed whenever the package
# is imported (CLI, tests, background jobs). They pass through unless the
# environment names a guarded root or the offline/test mode, so a process that
# forgot to arm them cannot exist.
from wmed import safety as _safety  # noqa: E402

_safety.arm_process_guards()
del _safety

# 2026-09-27: the campaign network meter is installed the same way. It is a
# pass-through until the environment declares an allowance (wmed.netbudget),
# which it then reads per request, so a direct workflow call, a script or a
# resumed run is metered exactly like the CLI.
from wmed import netbudget as _netbudget

_netbudget.ensure_installed()
del _netbudget
