"""Read-only binding of the Minecraft V2 attic, initial locked script, takes and listening report."""
from pathlib import Path
import sys

import catalog_raw as raw
import clock110
import flight110 as flight
import voice110
from flight110 import ROOT, GATE, require
from series import A, P, W, read, sha

SOURCE='a24211a3df9dec6f9195f8d2d4d6a80012c233692ae6842080d1862a714060f3'
START='6640eb68cc815f4196f45e8bd567bfc79c4778399a4db1dfe75bda1f83653c56'
PLAN='86e2b86c1dd58e17f5bf385a49b27a97627a981fdef6d3e58216980607f26194'


def launch():
    raw.sources()
    record=voice110.recording
    spec=record.sources(SOURCE)
    config=raw.checked(A/'110/profile.json',raw.checks.PROFILE)
    start=raw.checked(ROOT/'voice-start-1.json',START)
    require(start['engine']==config['engine'] and start['plan']==spec['plan']==PLAN
            and start['source']==SOURCE and start['driver']==sha(record.driver)
            and start['recording']==sha(P/'catalog_voice.py') and start['n']==spec['n']==110
            and spec['trial']==sha(record.lock.TRIAL) and spec['bridge']==sha(record.lock.BRIDGE),
            'Wrong source or launch')
    plan=raw.checked(record.lock.PLAN,PLAN)
    require(plan['visualStudy']==spec['observation'] and plan['status']=='locked'
            and plan['n']==110 and plan['contactStudy']==flight.STUDY_SHA
            and len(plan['lines'])==spec['count']==59,'Unexpected script')
    return plan,config


def readiness():
    plan,config=launch()
    voice=ROOT/('voice-'+PLAN+'.json')
    if not voice.is_file():
        return dict(complete=False,takesFound=len(list((A/'110').glob('110-*.wav'))))
    data=read(voice)
    require(data['n']==110 and data['planSha']==PLAN and data['profile']==config
            and len(data['items'])==59 and all(data[k] is False for k in ('approved','listened','asrChecked')),
            'Changed voice lineage')
    prefix=sha(voice)[:20]
    return dict(complete=True,voice=sha(voice),samples=data['samples'],
                blind=(ROOT/('blind-'+prefix)/'audit.json').is_file(),
                monitor=(ROOT/('monitor-'+prefix)/'inputs.json').is_file())


def validate(gate,issues):
    require(gate['n']==110 and gate['plan']==PLAN and gate['retakes']==gate['revisions']==[]
            and type(gate['reused']) is int and gate['reused']==0 and not gate['holds']
            and flight._same(gate['flags'],issues)
            and gate['acceptedRaw'] is gate['listened'] is True and gate['mixedListening'] is False
            and all(gate.get(k,False) is False for k in ('humanApproved','humanListening','releaseApproved',
                                                         'uploaded','publicUseConfirmed'))
            and gate['notes'] and all(isinstance(x,str) and x.strip() for x in gate['notes']),
            'Recheck the initial narration, listener notes and all flags')
    require(set(map(int,issues))<=set(gate['additionalChecks']),'Listen to flagged takes closely')


def verify():
    pin=sha(GATE)
    gate=read(GATE)
    job=flight.reviewed()
    plan,config=launch()
    voice=raw.checked(ROOT/('voice-'+PLAN+'.json'),gate['voice'])
    require(voice['profile']==config and readiness()['complete'],'Voice not finished')
    audit,words,parts,issues=raw.blind(110,gate,plan,voice)
    validate(gate,issues)
    raw.verify_copy(110,gate,voice,parts)
    require(flight._same(job,clock110.packets()) and sha(W/job['score'])==flight.NATIVE_SHA
            and job['gameFrames']==job['uniqueGameFrames']==564 and job['nativeImages']==1074
            and sha(GATE)==pin,'Drift in time, motion, game clips or listening evidence')
    return dict(driver=sha(Path(__file__)),checker=sha(P/'catalog_raw.py'),gate=pin,
                source=SOURCE,voice=gate['voice'],audit=gate['audit'],timing=gate['timing'])


if __name__=='__main__':
    if len(sys.argv)!=1: raise SystemExit('Read-only. Omit arguments.')
    print(verify() if GATE.exists() else readiness())
