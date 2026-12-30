"""Recheck the complete Balatro marble study against the photographed V2 board."""
import inspect_labs as common
from revision121 import pilot121_v2 as pilot
import prep121

PINS = {
    "revision121/pilot121_v2.py": "ae1812c665b2e4f580cd5fbc942e142fff64ea7d71ba4b0ad1927a94188ef90d",
    "score121.py": "88bbf5e8478d80b48575b5db6778897a7171daffad348db5c150db88ff0172a5",
    "guide121.py": "3f1cd7912168780f710b0d3cec1a1a134b8a0a459f69a5fcd5dc482f30c5622d",
    "tickets121.py": "ccb4938ddf30a4d276a84649307ec003e2d4a45eb6ed2bc105bf83836014e5b7",
    "pilot121.py": "e0136150be7ffa6fad10d05b0c80c668b4f2ed4b8241c65342e5fa1a10d40c40",
    "inspect_pairs.py": "44e439281ab61f1f60749254b10aca75d4dd27efcbe0816c6eeba2849ceade8e",
    "capture_labs.py": "abc2674d719a81afa2a34cd6be31dc4b9d52df91fdbf8c5955fa0d89d6f35872",
    "prep121.py": "930c843fa91f7dd630d7b5126e6970be8da009fb70c7fbf5376c4c1f34d3014d"
}


def assess(i,raw,pose,logs):
    reading, = logs
    pilot.check_axis(raw)
    pilot.check_trace(i,pose,reading)
    prep121.check_trace(i,pose,reading)
    panel = pilot.annotate(raw,pose,reading)
    return dict(visible=pilot.pixels(pose,reading,raw,panel),labels=list(pilot.explanation(pose,reading)),
                centres=reading['centres'],states=reading['states'],edge=reading['edge'],
                seats=reading['seated'],measured=reading['observed'])


def verify(key,exit_sha,*,pulse):
    return common.verify(121,key,exit_sha,pulse=pulse,assess=assess,pins=PINS)
