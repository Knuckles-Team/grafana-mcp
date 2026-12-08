"""The content renderers of the Grafana connector.

Pure functions from the authored source and the committed tool snapshot to
the package's generated content: skills, prompts and the ontology rollup.
No renderer performs I/O; the generator script writes the bytes.
"""

from grafana_mcp.content_gen.errors import ContentError  # noqa: F401

__all__ = ["ContentError"]
