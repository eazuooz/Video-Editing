"""Two survey rovers share a plaza. A view filter alone leaks collisions."""
from dataclasses import dataclass, replace

STREET, RING = 1, 2
BOTH = STREET | RING


@dataclass(frozen=True)
class Actor:
    name: str
    group: int = STREET
    visible: bool = True
    solid: bool = True
    target: bool = True


def project(viewer, item, *, view_only=False):
    if viewer.group not in (STREET, RING) or item.group not in (STREET, RING, BOTH):
        raise ValueError("unknown arena")
    overlap = bool(viewer.group & item.group)
    active = overlap or view_only
    return [overlap and item.visible, active and item.solid, active and item.target]


def plaza(active, *, view_only=False):
    rovers = [Actor("blue"), Actor("gold"), Actor("spectator"),
              Actor("pad", solid=False, target=False), Actor("beacon", BOTH),
              Actor("marker", RING, solid=False, target=False)]
    if active:
        rovers[:2] = [replace(r, group=RING) for r in rovers[:2]]
    return {v.name: {i.name: project(v, i, view_only=view_only)
                     for i in rovers if i.name != v.name} for v in rovers[:3]}


def report():
    return dict(flags=["visible", "solid", "targetable"], before=plaza(False),
                faulty=plaza(True, view_only=True), matched=plaza(True), restored=plaza(False))
