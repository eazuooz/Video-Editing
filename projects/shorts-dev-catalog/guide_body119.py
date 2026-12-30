"""Bilingual TABS guide for the 13 views outside support119.

Use ticks119.ticks(cue) and prep119.scheduled(id,position,STARTS)[0] for row.
Look up state_map119.cover(... )['route'][str(id)][position] and give panel the
authenticated source RGB, its own four trace rows and the checked solver archive
(trial -> tick -> record). The source id may differ from the requested id.
reached means output frame >= cue['anchorFrame'], not a guessed word time.
"""
from math import cos, dist, radians, sin
from PIL import Image, ImageDraw

import arm119
from checks119 import check, position, project
from guide119 import GOLD, INK, MINT, PAPER, ROSE, ring, text
from impact119 import STEP, RISE
import state_map119 as states
import support119
import ticks119

STARTS = dict(support119.STARTS,carry=5)
PHRASES = {i:phrase for i,phrase in ticks119.PHRASES.items() if i not in support119.PHRASES}


def _validate(row,cameras,archive,reached):
    i,k = row['id'],row['tick']
    check(i in PHRASES and type(reached) is bool and len(cameras)==4,'Not a body guide')
    expected,t = states.prep.scheduled(i,k,STARTS)
    at = ticks119.HIT.get(i,0)
    check(row==expected and (k>=at if reached else k<at or k==at==0),'Wrong phrase or pose')
    first = cameras[0]
    src = states.score.pose(first['id'],first['tick'])
    check(states.visual_key(row,t)==states.visual_key(src,t),'Mismatched camera family')
    states.verify_camera(src,t,first['frame'],cameras)
    for top,c in zip(cameras[:2],cameras[2:]):
        f = archive[c['trial']][c['time']]
        check(f['tick']==c['time'] and c['width']>0 and len(c['centres'])==2*len(f['pieces'])
              and all(c[s]==cameras[2][s] for s in ('width','right','up','centre')),'Paired cameras')
        if row['view'] in (5,6,10,11):
            check(c['right']['x']>.999 and c['up']['y']>.999,'Not a front view')
        else:
            check(all(top[s]==c[s] for s in ('centres','contacts','width','right','up','centre')),
                  'Mismatched outfit and shape')
    return t


def _diagram(frame,step,stage):
    # The tread projects below y=540 in the native t=0 framing. Draw a labelled
    # side section in the lower cell using the measured foot bounds, not a mark
    # clamped to the frame edge. The upper pair remains the native capture.
    feet = []
    for j in (9,12):
        foot = frame['pieces'][j]
        x,y,_ = position(frame,j)
        radius = foot['radius']
        check(abs(y-radius-.36)<.001 and abs(x-(len(feet)+.5)*STEP)<.001,'Drop fixture changed')
        feet.append((round(270+(x-STEP)*500),round(342-y*500),
                     round((radius+foot['pole'])*500),round(radius*500)))
    return dict(feet=feet,measure=stage>=29,floor=stage>=(31 if step else 30),
                drop=round(RISE*500) if step and stage>=31 else 0)


def describe(row,cameras,archive,lang,*,reached):
    """Check the source and return a serializable description without reading pixels."""
    check(lang in ('ko','en'),'Unknown guide language')
    t = _validate(row,cameras,archive,reached)
    i,v = row['id'],row['view']
    stage = i if reached else i-1
    def tr(ko,en):
        return ko if lang=='ko' else en
    # Keep the previously inspected two-centre measurement and upper-arm speed
    # gauges. No line between elbow centres until the separation is named.
    arm = v==4 and stage>=18 or v==12 and stage>=51
    marks = [[],[]]
    if arm:
        labels = arm119.labels(row,cameras,archive,lang)
        return dict(time=t,labels=labels,marks=marks,arm=True)
    labels = [tr('왼쪽 인형','Left figure'),tr('오른쪽 인형','Right figure'),'','']
    for col,c in enumerate(cameras[2:]):
        trial,when = c['trial'],c['time']
        f = archive[trial][when]
        def centre(j):
            xy = c['centres'][j*2:j*2+2]
            check(dist(xy,project(c,position(f,j)))<.08,'Body marker moved')
            return tuple(xy)
        def add(kind,*args):
            marks[col].append((kind,*args))
        def focus(xy,color=GOLD,radius=24):
            check(all(radius+4<z<536-radius for z in xy),'Clipped body guide')
            add('ring',tuple(xy),color,radius)
        if v in (1,2):
            physical = f['mode']=='physics'
            top = tr('물리 계산','Physics') if physical else tr('달리기 재생','Run cycle')
            bottom = tr('관절과 충돌 모양','Joints and shapes')
            if stage in (6,7):
                focus(centre(9),GOLD,34)
                bottom = tr('인형의 오른발','Right foot')
            elif i in (8,9):
                focus(centre(12),MINT,34)
                bottom = tr('왼발','Left foot')
                if col and stage==9 and 5<=t<=6:
                    hit = f['hits'][0]
                    check(hit['item']==12 and (hit['method'],hit['impulse']['y']>0)==
                          (('overlap',False) if t==5 else ('solver',True)),'Unexpected landing')
                    bottom = tr('왼발이 겹침','Foot overlaps') if t==5 else tr('첫 충격','First impact')
            elif i==10:
                focus(centre(0),MINT,36)
                bottom = tr('골반 높이','Hip height')
                if reached:
                    bottom += f" {position(f)[1]*100:.1f} cm"
        elif v==3:
            top = tr('겉모습','Outer skin') if cameras[col]['skin'] else tr('충돌 모양','Collision shapes')
            bottom = tr('같은 자세','Same pose')
            if stage in (13,14):
                head = stage==13
                focus(centre(2 if head else 4),GOLD,49 if head else 46)
                bottom = tr('머리 · 공','Head · sphere') if head else tr('팔 · 둥근 막대','Arm · capsule')
            elif stage==15:
                focus(centre(12),GOLD,36)
                bottom = tr('왼발이 겹침','Foot overlaps') if t==5 else tr('왼발을 보세요','Watch the left foot')
        elif v==4:
            top = tr('관절 연결','Jointed parts') if col else tr('연결 해제','Loose parts')
            bottom = tr('비탈에 낙하','On a slope') if stage>=17 else tr('같은 마디','Same parts')
            if stage>=16:
                focus(centre(3),MINT,22)
        elif v in (5,6):
            check(dist(project(c,(0,0,0)),c['point'])<.08,'Knee pivot moved')
            top = tr('무릎 축','Knee axis')
            if stage>=22:
                top = tr('기준 자세','Reference') if v==5 and not col else tr('제한 없음','No stop')
            if v==6 and stage<25:
                top = tr('곧게 편 다리','Straight leg')
            elif v==6 and i==27:
                top = tr('다시 비교','New comparison')
                if reached:
                    top = tr('뒤로 접기','Bend back') if col else tr('앞쪽 제한','Forward stop')
            elif v==6 and col:
                top = tr('모형 설정 0~110°','Model 0–110°')
            if stage>=20:
                focus(c['point'],GOLD,29)
            angle = f['angle']
            bottom = tr('무릎을 보세요','Watch the knee') if stage<21 else tr('경첩','Hinge')
            if stage>=22:
                if stage!=23:
                    bottom = f"{0 if abs(angle)<.05 else angle:.1f}°"
                else:
                    bottom = tr('곧은 선','Straight line')
                add('axis',tuple(c['point']),round(.4*540/c['width']),ROSE if angle<-.1 else PAPER)
            if i==26 and reached and col:
                check(abs(angle)<.1,'Not at the stop')
                bottom = tr('0°에서 멈춤','Stops at 0°')
        elif v==7:
            top = tr('같은 출발 자세','Same pose')
            diagram = _diagram(f,col,stage)
            add('section',diagram)
            bottom = tr('도식 · 두 발','Diagram · feet')
            if stage>=29:
                bottom = tr('도식 · 높이 36 cm','Diagram · 36 cm')
            if diagram['floor']:
                top = tr('계단','Stairs') if col else tr('평지','Flat ground')
        elif v in (10,11):
            p = centre(0)
            top = tr('밀기 전','Before push') if v==10 and not col else tr('상자','Block')
            bottom = tr('무게중심','Centre of mass') if stage>=45 else tr('공중에 띄움','In midair')
            show = stage>=46 if v==10 else stage>=48 and (i!=50 or reached)
            if stage>=45:
                focus(p,PAPER,17)
            if show and (v==11 or col):
                height = states.score.IMPULSES[trial]
                check(dist(project(c,(0,height,0)),c['point'])<.08,'Wrong push location')
                top = {0:tr('중앙 밀기','Centre push'),.25:tr('위 25 cm','25 cm above'),
                       -.25:tr('아래 25 cm','25 cm below')}[height]
                if when<=8:
                    add('push',tuple(c['point']),MINT if height<0 else GOLD)
            if v==10 and show:
                bottom = f"{f['pieces'][0]['v']['x']:.1f} m/s"
            elif v==11 and show:
                speed = f['pieces'][0]['w']['z']
                if abs(speed)>.01:
                    add('spin',p,1 if speed<0 else -1)
                bottom = f"{f['travel']*100:.1f} cm" if when<=8 else f"{f['travel']*100:.0f} cm"
                bottom += ('  '+tr('회전 없음','No spin') if abs(speed)<.01 else
                           '  '+tr('시계 방향','CW') if speed<0 else '  '+tr('반시계 방향','CCW'))
        elif v==12:
            top,bottom = tr('같은 자세','Same pose'),tr('위팔','Upper arm')
            focus(centre(3),MINT,19)
        elif v==13:
            top = tr('관절과 충돌 모양','Joints and shapes') if col else tr('겉모습','Outer skin')
            bottom = tr('달리기 재생','Run cycle') if when<0 else tr('물리 전환','Physics')
            if stage>=54:
                focus(c['shoulder'],MINT,22)
            if stage>=56:
                focus(centre(0),GOLD,30)
                bottom = tr('래그돌','Ragdoll')
        elif v==14:
            top = tr('같은 달리기','Same run')
            bottom = tr('골반','Hips')
            focus(centre(0),GOLD,24)
            if stage>=58:
                top = tr('비교 대상','Other runner') if col else tr('자세만 복사','Pose only')
                if stage>=59 and not col:
                    top = tr('속도 지우기','Speed cleared')
                if stage>=61 and col:
                    top = tr('속도 이어받기','Speed carried over')
                if i==60:
                    top = tr('다시 보기','Replay')
                    bottom = tr('직전 두 자세','Two poses') if reached else tr('출발 직전','Before switch')
                elif when>=0:
                    # Compare signed x travel on a common horizontal ruler.
                    # Camera depth and hip descent must not change its length.
                    cm = round(f['travel']*100)
                    bottom = tr('출발선','Start') if not cm else (
                        tr('앞으로','Forward') if cm>0 else tr('뒤로','Back'))
                    if stage>=62:
                        bottom += f' {abs(cm)} cm'
                    x = c['launch'][0]
                    check(dist(c['launch'],project(c,position(archive[trial][0])))<.08,'Start moved')
                    add('travel',x,x+f['travel']*540*c['right']['x']/c['width'])
        else:
            check(v==15,'Missing body view')
            top = tr('계단','Stairs') if col else tr('평지','Flat ground')
            if i==63:
                focus(c['launch'],MINT,25)
                bottom = tr('처음 골반 위치','Starting hips')
            elif i==64:
                bottom = tr('정강이를 보세요','Watch the shin')
                if reached:
                    mark = support119._impact(c,archive,11)
                    focus(mark['xy'],MINT,22)
                    bottom = tr('아래 단에 닿음','Lower tread') if col else tr('평지에 닿음','Flat ground')
            else:
                focus(centre(0),GOLD,29)
                bottom = tr('골반 높이','Hip height')
                if reached:
                    top = tr('맨 윗단 0 cm','Top step 0 cm') if col else tr('평지 0 cm','Ground 0 cm')
                    bottom += f" {position(f)[1]*100:+.1f} cm"
        labels[col],labels[col+2] = top,bottom
    return dict(time=t,labels=labels,marks=marks,arm=False)


def _draw(pen,kind,*args):
    def line(points,color,width=6):
        pen.line(points,INK,width+4)
        pen.line(points,color,width)
    if kind=='ring':
        ring(pen,*args)
    elif kind=='axis':
        (x,y),length,color = args
        for j in range(34,length+21,26):
            line([(x,y+j),(x,y+j+13)],color,5)
    elif kind=='section':
        section, = args
        pen.rectangle((0,0,539,539),INK)
        for x,y,w,h in section['feet']:
            pen.rounded_rectangle((x-w,y-h,x+w,y+h),radius=h,fill=MINT,outline=PAPER,width=4)
        if section['measure']:
            x,y,w,h = section['feet'][0]
            a = y+h
            line([(x-w,a),(53,a),(53,342),(x,342)],GOLD)
            line([(37,a),(69,a)],GOLD)
            line([(37,342),(69,342)],GOLD)
        if section['floor']:
            b = 342+section['drop']
            pen.polygon([(120,342),(270,342),(270,b),(420,b),(420,498),(120,498)],'#324a61')
            line([(120,342),(270,342),(270,b),(420,b)],PAPER,9)
    elif kind=='push':
        (x,y),color = args
        line([(x-122,y),(x-42,y)],color,10)
        pen.polygon([(x-17,y),(x-51,y-19),(x-51,y+19)],color,INK,3)
    elif kind=='spin':
        (x,y),sign = args
        # Draw on the lower orthographic comparison alone. Unity's +z
        # rotation looks counterclockwise because screen y points down.
        pts = [(x+51*cos(radians(a)),y+51*sin(radians(a)))
               for a in range(-160,-19,5)]
        if sign<0:
            pts.reverse()
        line(pts,GOLD,7)
        u,v = pts[-1]
        pen.polygon([(u+sign*5,v+15),(u-sign*18,v-8),(u+sign*9,v-17)],GOLD,INK,2)
    elif kind=='travel':
        x,end = args
        line([(x,484),(x,522)],PAPER)
        line([(x,503),(end,503)],GOLD,7)
        pen.ellipse((end-8,495,end+8,511),GOLD)
    else:
        raise ValueError(kind)


def panel(rgb,row,cameras,archive,lang,*,reached):
    check(rgb.mode=='RGB' and rgb.size==(1080,1080),'Expected four native 540px cells')
    guide = describe(row,cameras,archive,lang,reached=reached)
    if guide['arm']:
        return arm119.panel(rgb,row,cameras,archive,lang)
    tile = Image.new('RGB',(984,984),INK)
    pen = ImageDraw.Draw(tile)
    for j,label in enumerate(guide['labels']):
        col,side = j%2,j//2
        x,y = 540*col,540*side
        cell = rgb.crop((x,y,x+540,y+540))
        if side:
            draw = ImageDraw.Draw(cell)
            for mark in guide['marks'][col]:
                _draw(draw,*mark)
        tile.paste(cell.resize((432,432),Image.Resampling.LANCZOS),(60+432*col,60+492*side))
        text(pen,276+432*col,29+492*side,label,PAPER if side else (MINT,GOLD)[col])
    for y in (60,552):
        pen.line((492,y,492,y+431),INK,width=5)
    return tile
