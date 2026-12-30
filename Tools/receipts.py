"""Fail on missing runtime checks and extract compact, path-free receipts."""
from csv import DictReader
from pathlib import Path
from collections import Counter
import json
import os
import re
import shutil
from xml.etree import ElementTree

ROOT=Path(__file__).resolve().parents[1]
PROJECT=Path(os.getenv('WP_PROJECT',ROOT))
CACHE=PROJECT/'.local'
OUT=ROOT/'docs/qa/rpg/desktop'
TRIALS={
    'atlas-day':'ATLAS_DAY OK','atlas-reload':'ATLAS_RELOAD OK',
    'atlas-post':'ALBUM_CAPTURE OK','atlas-letter':'ALBUM_REOPEN OK',
    'atlas-rail':'RAIL_PROOF OK','atlas-return':'RAIL_REOPEN OK','atlas-rain':'RAIN_PROOF OK',
    'atlas-supper':'SUPPER_PROOF OK','atlas-hunt':'HUNT_PROOF OK',
    'atlas-verse':'VERSE_PROOF OK','atlas-mastery':'MASTERY_PROOF OK',
    'atlas-port':'PORT_PROOF OK copied=False','atlas-copy':'PORT_PROOF OK copied=True',
    'atlas-zones':'REGION_PROOF OK','atlas-wild':'ATLAS_WILD OK','atlas-ride':'ATLAS_RIDE OK',
    'atlas-turtle':'DECK_PROOF OK full=True','atlas-deck':'DECK_PROOF OK full=False',
    'atlas-tide':'TIDE_PROOF OK','atlas-hearth':'HEARTH_PROOF OK','atlas-fitting':'FITTING_PROOF OK',
    'atlas-combat':'COMBAT_PROOF OK','atlas-vistas':'TRAVELOGUE OK','atlas-measure':'ATLAS_METER',
    'raid-solo':'RAID_OK role=solo','raid-host':'RAID_OK role=host','raid-guest':'RAID_OK role=guest',
    'qa-make':'QA_CREATED','qa-open':'QA_RELOADED','qa-legacy':'QA_LEGACY','rehearse':'FILM FINISHED'
}
FAIL=re.compile(r'PROOF STOP|Exception:|inactive controller|Shader error|Assertion failed|errors=[1-9]')
WITNESS=re.compile(r'^(WINDPOST Unity |(?:[A-Z]+_)+[A-Z]+|PILOT |OBSERVE |HEARTH |TORTOISE |FILM FINISHED |SNAP |DECK_)')
def validate(data):
    clean={}
    for trial,marker in TRIALS.items():
        log=data[trial]
        if FAIL.search(log) or marker not in log or log.count("PROOF_END errors=0")!=1:
            raise ValueError(f"{trial} needs investigation")
        def printable(s):
            if s.startswith("SNAP "):return s.split(" fps=")[0]
            return s.split(" store=")[0]
        clean[trial]=[printable(s) for s in log.splitlines() if WITNESS.match(s)]
    def tag(trial,name):
        return re.search(r'(?:^| )'+name+r'=(\w+)',data[trial],re.M)[1]
    for a,b,name in [('atlas-day','atlas-reload','first'),('atlas-post','atlas-letter','avatar'),('atlas-rail','atlas-return','avatar')]:
        if tag(a,name)!=tag(b,'avatar'):raise ValueError(f"Identity changed: {a}")
    if tag('raid-host','voyage')!=tag('raid-guest','voyage'):
        raise ValueError("Unmatched raid session")
    for trial in ['raid-host','raid-guest']:
        if 'rejoin=1 awards=1 receipts=1' not in data[trial]:raise ValueError("Missing reconnect or acknowledgement")
    if 'RAID_INTERRUPT role=guest' not in data["raid-guest"]:raise ValueError("Unexercised reconnect")
    def winner(trial):
        line=next(s for s in data[trial].splitlines() if s.startswith("RAID_OK "))
        return re.search(r" gates=4 frame=(\d+)",line)[1]
    if winner("raid-host")!=winner("raid-guest"):raise ValueError("Divergent settlement")
    return clean
def export():
    logs={k:(CACHE/(k+'.log')).read_text(errors='replace') for k in TRIALS}
    trial_lines=validate(logs)
    OUT.mkdir(exist_ok=True,parents=True)
    for name,lines in trial_lines.items():
        (OUT/f"{name}.txt").write_text("\n".join(lines)+"\n")
    meta={}
    for mode in ['EditMode','PlayMode']:
        x=ElementTree.parse(CACHE/(mode+'.xml')).getroot()
        if x.get('result')!='Passed' or int(x.get('passed'))==0:raise ValueError(mode)
        meta[mode]={name:x.get(name) for name in ('passed','failed','skipped','duration')}
        cases=[{k:r.get(k) for k in ('fullname','result','duration')} for r in x.iter('test-case')]
        (OUT/(mode+'.json')).write_text(json.dumps(cases,indent=2)+'\n')
    for mode in ['AtlasAudit','FrameGameView','Mac']:
        lines=(CACHE/(mode+'.log')).read_text(errors='replace').splitlines()
        entries=[s for s in lines if re.match(r'^(?:INSPECTOR|GfxDevice: creating|MODEL |POST_RUN|HUNT_|SUPPER_|MASTERY_|RELAY_|COMBAT_|ATLAS_|TRADE_|PET_|WINDPOST_BUILD|WORLD_|TOTAL_TRIANGLES)',s)]
        (OUT/(mode+'.txt')).write_text('\n'.join(entries)+'\n')
    data=CACHE/'atlas-measure/samples.csv'
    with data.open() as fp: rows=list(DictReader(fp))
    if Counter(r["scenario"] for r in rows)!={name:360 for name in ("bedroom","rain-market","rain-balanced","budget","caravan","fight","sparks","ice","flight")}:
        raise ValueError("Missing frame samples")
    if not all(0<float(r["frame_ms"])<60000 for r in rows):raise ValueError("Invalid frame length")
    shutil.copyfile(data,OUT/'samples.csv')
    meta['player']={name:int(re.search(r'PROOF_END errors=0 frames=(\d+)',log)[1]) for name,log in logs.items()}
    (OUT/'summary.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('QA_OK',len(logs),'sequences',len(rows),'frame samples')
if __name__=='__main__':export()
