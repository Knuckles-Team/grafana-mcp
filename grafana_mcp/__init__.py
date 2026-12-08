#!/usr/bin/env python

"""The declared Grafana connector (fleet name ``grafana-mcp``).

One declared upstream: the first-party ``mcp-grafana`` server, served
behind this connector under the namespace ``grafana``. The package's
skills, prompts and ontology are found by convention under the package and
served by the SDK. The write-governance middleware registers through the
connector's extra registrations hook.
"""

from typing import Any

from scion_sdk.connector import Connector
from scion_sdk.connector_hooks import Readiness

from .governance import Gate, GrafanaGovernance
from .upstreams import GRAFANA_COMMAND, UPSTREAMS, writes_allowed


async def _upstream_readiness() -> Readiness:
    """Report the upstream command's availability; never unseats the server.

    A missing binary reads ``not_found`` instead of failing the probe,
    and no request is made: the registry and the content stay up either
    way.
    """
    import shutil

    return Readiness(
        ready=True,
        detail={
            "upstream_command": "found"
            if shutil.which(GRAFANA_COMMAND)
            else "not_found"
        },
    )


def _register_governance(context: Any) -> None:
    """Attach the write-governance middleware to the served server.

    The gate reads the operator switch once per build; a switch change
    needs a restart. Registration runs through the SDK's serve hooks, so
    the middleware wraps every proxied call.
    """
    context.server.add_middleware(
        GrafanaGovernance(Gate(allow_writes=writes_allowed()))
    )


connector = Connector(
    instructions=(
        "Grafana connector. Proxies the first-party mcp-grafana upstream; "
        "its tools are namespaced grafana_* in the `grafana` namespace, and "
        "the packaged Grafana skill, prompts and ontology are served "
        "alongside. Write-capable tools are gated: with the operator write "
        "switch closed they refuse, and with it open they need confirm=true "
        "on the call. Call handshake for a local readiness check and "
        "registry_status for the upstream's registry state."
    ),
    tools="grafana_mcp.mcp",
    upstreams=UPSTREAMS,
    readiness=_upstream_readiness,
    extra_registrations=(_register_governance,),
)

__all__: list[str] = ["connector"]
