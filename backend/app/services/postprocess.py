"""Post-processing: validation, normalization, computed items, summary."""

import logging
import re
from typing import Any, Dict, List

from app.models.mto import (
    Component,
    ComponentCategory,
    LineItem,
    MTOReport,
    MTOSummary,
    ProjectInfo,
)

logger = logging.getLogger(__name__)

MM_TO_INCH = 0.0393701
FEET_TO_METER = 0.3048


def _parse_size_to_inches(size: str | None) -> str | None:
    if not size:
        return size
    size = size.strip()
    mm_match = re.match(r"^(\d+(?:\.\d+)?)\s*mm$", size, re.IGNORECASE)
    if mm_match:
        inches = float(mm_match.group(1)) * MM_TO_INCH
        return f'{inches:.2f}"'
    return size


def _normalize_length(length: float | None, unit_hint: str | None = None) -> float | None:
    if length is None:
        return None
    if unit_hint and "ft" in unit_hint.lower():
        return round(length * FEET_TO_METER, 3)
    return round(length, 3)


def _normalize_component(comp: Component) -> Component:
    data = comp.model_dump()
    data["size"] = _parse_size_to_inches(data.get("size"))
    if data.get("length_m") is not None:
        data["length_m"] = _normalize_length(data["length_m"])
    return Component(**data)


def _normalize_line_item(item: LineItem) -> LineItem:
    data = item.model_dump()
    data["size"] = _parse_size_to_inches(data.get("size"))
    if data.get("length_m") is not None:
        data["length_m"] = _normalize_length(data["length_m"])
    return LineItem(**data)


def _add_computed_items(line_items: List[LineItem], components: List[Component]) -> List[LineItem]:
    """For each flange, add gasket and bolt set."""
    flange_count = sum(
        1
        for c in components
        if c.category == ComponentCategory.FLANGE
    ) + sum(
        1 for item in line_items if item.category == ComponentCategory.FLANGE
    )

    if flange_count == 0:
        return line_items

    existing = {item.description.lower() for item in line_items}
    next_num = max((item.item_number for item in line_items), default=0) + 1
    computed: List[LineItem] = []

    if "gasket" not in " ".join(existing):
        computed.append(
            LineItem(
                item_number=next_num,
                description="Gasket (computed per flange)",
                category=ComponentCategory.GASKET,
                quantity=flange_count,
                unit="EA",
                notes="Auto-generated: 1 gasket per flange",
            )
        )
        next_num += 1

    if "bolt" not in " ".join(existing):
        computed.append(
            LineItem(
                item_number=next_num,
                description="Bolt set (computed per flange)",
                category=ComponentCategory.BOLT_SET,
                quantity=flange_count,
                unit="SET",
                notes="Auto-generated: 1 bolt set per flange",
            )
        )

    return line_items + computed


def _calculate_summary(line_items: List[LineItem], components: List[Component]) -> MTOSummary:
    categories: Dict[str, int] = {}
    total_pipe_length = 0.0
    fitting_count = 0
    valve_count = 0
    flange_count = 0
    support_count = 0

    for item in line_items:
        cat = item.category.value
        categories[cat] = categories.get(cat, 0) + int(item.quantity)
        if item.category == ComponentCategory.PIPE and item.length_m:
            total_pipe_length += item.length_m * item.quantity
        elif item.category == ComponentCategory.FITTING:
            fitting_count += int(item.quantity)
        elif item.category == ComponentCategory.VALVE:
            valve_count += int(item.quantity)
        elif item.category == ComponentCategory.FLANGE:
            flange_count += int(item.quantity)
        elif item.category == ComponentCategory.SUPPORT:
            support_count += int(item.quantity)

    for comp in components:
        cat = comp.category.value
        if cat not in categories:
            categories[cat] = int(comp.quantity)

    return MTOSummary(
        total_items=len(line_items),
        total_pipe_length_m=round(total_pipe_length, 3),
        fitting_count=fitting_count,
        valve_count=valve_count,
        flange_count=flange_count,
        support_count=support_count,
        categories=categories,
    )


def _ensure_line_items(components: List[Component], existing: List[LineItem]) -> List[LineItem]:
    if existing:
        return existing

    items: List[LineItem] = []
    for idx, comp in enumerate(components, start=1):
        desc = comp.type
        if comp.size:
            desc = f"{comp.type} {comp.size}"
        if comp.rating:
            desc += f" {comp.rating}"

        items.append(
            LineItem(
                item_number=idx,
                description=desc,
                category=comp.category,
                size=comp.size,
                rating=comp.rating,
                material=comp.material,
                quantity=comp.quantity,
                unit="M" if comp.category == ComponentCategory.PIPE and comp.length_m else "EA",
                length_m=comp.length_m,
                confidence=comp.confidence,
            )
        )
    return items


def postprocess_mto(raw_data: Dict[str, Any]) -> MTOReport:
    """Validate, normalize, enrich, and return a complete MTO report."""
    project_info = ProjectInfo(**raw_data.get("project_info", {}))

    components = [
        _normalize_component(Component(**c))
        for c in raw_data.get("components", [])
    ]

    line_items = [
        _normalize_line_item(LineItem(**item))
        for item in raw_data.get("line_items", [])
    ]

    line_items = _ensure_line_items(components, line_items)
    line_items = _add_computed_items(line_items, components)
    summary = _calculate_summary(line_items, components)

    report = MTOReport(
        project_info=project_info,
        line_items=line_items,
        components=components,
        summary=summary,
    )
    logger.info(
        "Post-processed MTO: %d line items, %.2f m pipe",
        len(line_items),
        summary.total_pipe_length_m,
    )
    return report
