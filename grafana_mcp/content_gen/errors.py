"""The content errors of the Grafana connector.

One error type with a code, so a renderer failure names itself without
stack-prose in the gate output.
"""

from __future__ import annotations

#: The snapshot file is missing; run the refresh mode first.
CONTENT_SNAPSHOT_MISSING = "CONTENT_SNAPSHOT_MISSING"
#: Authored source names a tool the snapshot does not list.
CONTENT_SKILL_TOOL_UNKNOWN = "CONTENT_SKILL_TOOL_UNKNOWN"
#: A prompt names a tool the snapshot does not list.
CONTENT_PROMPT_TOOL_UNKNOWN = "CONTENT_PROMPT_TOOL_UNKNOWN"
#: A domain class names a parent outside the shared core catalog.
CONTENT_PARENT_UNKNOWN = "CONTENT_PARENT_UNKNOWN"


class ContentError(ValueError):
    """A renderer refusal; ``code`` is one of the constants above."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        message = code if not detail else f"{code}: {detail}"
        super().__init__(message)
