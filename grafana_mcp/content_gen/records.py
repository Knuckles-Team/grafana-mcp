"""The record shapes the renders read and the row parsers that build them.

Every dataclass carries its own ``from_*`` parser, so the authored rows
turn into records at their point of definition and ``sources.py`` stays
the loader and validator.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

#: The parents a domain class may name (shared core catalog).
ALLOWED_PARENTS = frozenset({"CreativeWork", "Document", "Artifact"})


@dataclass(frozen=True)
class AppClass:
    """One domain class of the Grafana pack, naming one allowed parent."""

    name: str
    parent: str
    description: str = ""

    @classmethod
    def from_items(cls, rows) -> tuple[AppClass, ...]:
        """Every authored class row, keeping well-formed rows only."""
        return tuple(
            cls(
                name=str(item["name"]),
                parent=str(item["parent"]),
                description=str(item.get("description", "")),
            )
            for item in rows or []
            if isinstance(item, dict) and item.get("name")
        )


@dataclass(frozen=True)
class Step:
    """One numbered step: one objective, the tool call and the check."""

    do: str
    check: str = ""
    tool: str = ""
    args: str = ""

    @classmethod
    def from_item(cls, raw) -> Step:
        """One authored step row: a bare string or a mapping."""
        if isinstance(raw, str):
            return cls(do=raw)
        return cls(
            do=str(raw["do"]),
            check=str(raw.get("check", "")),
            tool=str(raw.get("tool", "")),
            args=str(raw.get("args", "")),
        )


@dataclass(frozen=True)
class Recovery:
    """One error-recovery row."""

    symptom: str
    cause: str
    fix: str

    @classmethod
    def from_rows(cls, rows) -> tuple[Recovery, ...]:
        """Every authored recovery row, keeping well-formed rows only."""
        return tuple(
            cls(
                symptom=str(r["symptom"]),
                cause=str(r.get("cause", "")),
                fix=str(r["fix"]),
            )
            for r in rows or []
            if isinstance(r, dict) and r.get("symptom")
        )


@dataclass(frozen=True)
class Functionality:
    """One use case: an ordered tool list the prompt walks through."""

    name: str
    description: str
    tools: tuple[str, ...]
    steps: tuple[Step, ...] = field(default_factory=tuple)
    use_when: str = ""
    not_for: str = ""
    recovery: tuple[Recovery, ...] = field(default_factory=tuple)
    reads: tuple[str, ...] = field(default_factory=tuple)
    writes: tuple[str, ...] = field(default_factory=tuple)

    @classmethod
    def from_items(cls, rows) -> tuple[Functionality, ...]:
        """Every authored functionality block."""
        funcs = tuple(
            cls(
                name=str(item["name"]),
                description=str(item.get("description", "")),
                tools=tuple(str(t) for t in item.get("tools", [])),
                steps=tuple(Step.from_item(raw) for raw in item.get("steps", [])),
                use_when=str(item.get("use_when", "")),
                not_for=str(item.get("not_for", "")),
                recovery=Recovery.from_rows(item.get("recovery", [])),
                reads=tuple(str(v) for v in item.get("reads", [])),
                writes=tuple(str(v) for v in item.get("writes", [])),
            )
            for item in rows or []
            if isinstance(item, dict) and item.get("name")
        )
        _validate_steps(funcs)
        return funcs


def _validate_steps(funcs: tuple[Functionality, ...]) -> None:
    """A step may only name a tool of its own functionality."""
    for func in funcs:
        for step in func.steps:
            if step.tool and step.tool not in func.tools:
                raise ValueError(
                    f"{func.name}: step tool {step.tool!r} is not in its tool list"
                )


@dataclass(frozen=True)
class DataLocation:
    """Where one kind of Grafana data lives and how it is reached."""

    name: str
    where: str
    holds: tuple[str, ...] = field(default_factory=tuple)
    instance: str = ""
    read_tool: str = ""

    @classmethod
    def from_items(cls, rows) -> tuple[DataLocation, ...]:
        """Every authored data-location row, keeping well-formed rows only."""
        return tuple(
            cls(
                name=str(i["name"]),
                where=str(i.get("where", "")),
                holds=tuple(str(v) for v in i.get("holds", [])),
                instance=str(i.get("instance", "")),
                read_tool=str(i.get("read_tool", "")),
            )
            for i in rows or []
            if isinstance(i, dict) and i.get("name")
        )


#: The list-valued role fields, in declaration order.
_ROLE_LIST_FIELDS = (
    "functionalities",
    "reads",
    "writes",
    "approval_required",
    "never",
    "outputs",
)


@dataclass(frozen=True)
class Role:
    """One agent definition: the operator or a business role."""

    name: str
    title: str
    goal: str
    functionalities: tuple[str, ...]
    reads: tuple[str, ...] = field(default_factory=tuple)
    writes: tuple[str, ...] = field(default_factory=tuple)
    approval_required: tuple[str, ...] = field(default_factory=tuple)
    never: tuple[str, ...] = field(default_factory=tuple)
    outputs: tuple[str, ...] = field(default_factory=tuple)

    @classmethod
    def from_items(cls, rows) -> tuple[Role, ...]:
        """Every authored role block."""
        return tuple(
            cls(
                name=str(item["name"]),
                title=str(item.get("title", item["name"])),
                goal=str(item.get("goal", "")),
                **{
                    field_name: tuple(str(v) for v in item.get(field_name, []))
                    for field_name in _ROLE_LIST_FIELDS
                },
            )
            for item in rows or []
            if isinstance(item, dict) and item.get("name")
        )


@dataclass(frozen=True)
class GrafanaSource:
    """The authored half of the connector's content."""

    app: str
    summary: str
    classes: tuple[AppClass, ...]
    functionalities: tuple[Functionality, ...]
    prerequisites: tuple[str, ...] = field(default_factory=tuple)
    data_locations: tuple[DataLocation, ...] = field(default_factory=tuple)
    recovery: tuple[Recovery, ...] = field(default_factory=tuple)
    roles: tuple[Role, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class ToolInfo:
    """One tool from the snapshot, in its upstream name."""

    name: str
    description: str
    input_schema: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ToolSnapshot:
    """The generated half: the upstream's tool list at refresh time."""

    app: str
    version: str
    tools: tuple[ToolInfo, ...]


def source_sections(document: dict[str, Any]) -> dict[str, Any]:
    """The tuple sections of one authored document."""
    return {
        "summary": str(document.get("summary", "")).strip(),
        "classes": AppClass.from_items(document.get("classes", [])),
        "functionalities": Functionality.from_items(document.get("functionality", [])),
        "prerequisites": tuple(str(v) for v in document.get("prerequisites", [])),
        "data_locations": DataLocation.from_items(document.get("data_locations", [])),
        "recovery": Recovery.from_rows(document.get("recovery", [])),
        "roles": Role.from_items(document.get("roles", [])),
    }
