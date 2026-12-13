"""One-cell teaching model for 041. Geometry is half-open, measured in grid cells.
It is deliberately independent of the platformer's internal resolution and constants.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Body:
    x:int
    y:int
    width:int=3
    height:int=4

    def offset(self,x,y):
        return Body(self.x+x,self.y+y,self.width,self.height)

    def hits(self,wall):
        return (self.x < wall.x + wall.width and wall.x < self.x+self.width
            and self.y < wall.y + wall.height and wall.y < self.y+self.height)

def advance(start,direction,solids,assist=True):
    if direction not in [(0,1),(1,0)]:raise ValueError(direction)
    def free(box):return not any(box.hits(wall) for wall in solids)
    if not free(start):raise ValueError('Invalid start')
    direct=start.offset(*direction)
    if free(direct):return [start,direct]
    if assist:
        candidates=[(-1,0),(1,0)] if direction==(0,1) else [(0,1)]
        for dx,dy in candidates:
            second=start.offset(dx,dy)
            end=second.offset(*direction)
            if free(second) and free(end):return [start,second,end]
    return [start]

def wall_jump(gap):
    return 0<=gap<=1

def lift_extra(ticks_since_stop):
    return 0<=ticks_since_stop<3

def compare():
    start=Body(0,0)
    roof=Body(2,4,6,2)
    step=Body(3,0,3,1)
    cases=[
        ('direct',(0,1),[roof],False),
        ('corner',(0,1),[roof],True),
        ('deep',(0,1),[Body(1,4,6,2)],True),
        ('sideBlocked',(0,1),[roof,Body(-1,0,1,3)],True),
        ('dash',(1,0),[step],True),
        ('headBlocked',(1,0),[step,Body(0,4,2,1)],True)]
    return {key:[[p.x,p.y] for p in advance(start,d,walls,assist)] for key,d,walls,assist in cases}
