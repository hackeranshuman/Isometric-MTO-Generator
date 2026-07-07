from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class ComponentCategory(str, Enum):
    PIPE = "pipe"
    FITTING = "fitting"
    VALVE = "valve"
    FLANGE = "flange"
    GASKET = "gasket"
    BOLT_SET = "bolt_set"
    SUPPORT = "support"
    INSTRUMENT = "instrument"
    OTHER = "other"


class ProjectInfo(BaseModel):
    project_name: Optional[str] = None
    drawing_number: Optional[str] = None
    line_number: Optional[str] = None
    revision: Optional[str] = None
    material_spec: Optional[str] = None
    design_pressure: Optional[str] = None
    design_temperature: Optional[str] = None


class LineItem(BaseModel):
    item_number: int
    description: str
    category: ComponentCategory
    size: Optional[str] = None
    rating: Optional[str] = None
    material: Optional[str] = None
    quantity: float = 1.0
    unit: str = "EA"
    length_m: Optional[float] = None
    notes: Optional[str] = None
    confidence: Optional[float] = None


class Component(BaseModel):
    category: ComponentCategory
    type: str
    size: Optional[str] = None
    rating: Optional[str] = None
    material: Optional[str] = None
    quantity: float = 1.0
    actuator_type: Optional[str] = None
    length_m: Optional[float] = None
    confidence: Optional[float] = None


class MTOSummary(BaseModel):
    total_items: int = 0
    total_pipe_length_m: float = 0.0
    fitting_count: int = 0
    valve_count: int = 0
    flange_count: int = 0
    support_count: int = 0
    categories: dict = Field(default_factory=dict)


class MTOReport(BaseModel):
    project_info: ProjectInfo = Field(default_factory=ProjectInfo)
    line_items: List[LineItem] = Field(default_factory=list)
    components: List[Component] = Field(default_factory=list)
    summary: MTOSummary = Field(default_factory=MTOSummary)
