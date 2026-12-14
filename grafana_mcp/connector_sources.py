"""Data sources of this connector, declared by tool name.

Served live as ``connector://resources``. The dashboard search is an upstream
tool: it is named here and declared in ``connector_contracts.UPSTREAM_TOOLS``.
"""

from __future__ import annotations

from scion_sdk.ingest.live_declaration import source_meta

SOURCES = (
    source_meta(
        tool="grafana_search_dashboards",
        source_id="grafana-dashboards",
        record_type="Dashboard",
        id_field="uid",
        title_field="title",
        pagination="page",
        page_param="page",
        page_size_param="limit",
        page_size=100,
        edges=[
            {
                "relationship": "observesService",
                "target_field": "folderTitle",
                "contract": "service-slo-link",
                "role": "reference",
            },
        ],
    ),
)

SCHEMA_VERSION = 2
