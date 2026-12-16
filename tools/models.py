"""Run with Blender in background mode. Design coordinates: forward, height, width."""
import bpy, bmesh, json, math, struct, sys, zlib
import numpy as np
from pathlib import Path
from mathutils import Vector

OUT = Path(__file__).resolve().parents[1] / 'Art'
OUT.mkdir(exist_ok=True)
NAVY, TIRE, METAL, WHITE = '274062', '202c46', '9dbbd2', 'fffcf0'
RED, GOLD, TEAL, MINT = 'fa443c', 'ffb817', '08b9bc', '8ad930'
BLUE, SKY, ORANGE, PINK = '2764e8', '67dcfc', 'ff761b', 'fd6585'
catalog = []
tiles = []
bpy.ops.wm.read_factory_settings(use_empty=True)

def xyz(p):
    return Vector((p[0], -p[2], p[1]))

def part(key, name='', angle=32):
    global active
    active = key
    pieces[key] = []
    if name:
        current['Parts'].append(dict(Id=key, Name=name, Angle=angle))

def shape(p, size, color, bevel, axis=None, sides=24):
    bm = bmesh.new()
    if axis is None:
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=(size[0], size[2], size[1]), verts=list(bm.verts))
    else:
        radius, length = size
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides,
                              radius1=radius, radius2=radius, depth=length)
    bm.normal_update()
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges)+list(bm.verts), offset=min(bevel, min(size)*.43),
                        segments=3, profile=.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    if axis is not None:
        rot = Vector((0,0,1)).rotation_difference(xyz(axis).normalized())
        for v in bm.verts:
            v.co.rotate(rot)
    bm.verts.index_update()
    points = [tuple(v.co + xyz(p)) for v in bm.verts]
    faces = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    pieces[active].append((points, faces, color))

def box(x,y,z,w,h,d,c,b=.095):
    shape((x,y,z),(w,h,d),c,b)

def disc(x,y,z,r,d,c,axis=(0,0,1),b=.028):
    shape((x,y,z),(r,d),c,b,axis,32)

def rod(p,q,r,c):
    a,b = Vector(p),Vector(q)
    shape((a+b)/2,(r,(a-b).length),c,r*.24,b-a,12)

def tire(x,y,z,r,d,hub=WHITE):
    disc(x,y,z,r,d,TIRE,b=.085)
    disc(x,y,z,r*.67,d+.022,hub)
    disc(x,y,z,r*.46,d+.045,METAL)
    disc(x,y,z,r*.23,d+.078,GOLD)

def wheels(r=.44,back=None,offset=1.28):
    part('Wheels','Колёса',12)
    for s in (-1,1):
        rear=back or r
        tire(-offset,rear,.88*s,rear,.4)
        tire(offset,r,.88*s,r,.4)

def seat(x,y,z=0,c=NAVY):
    box(x,y,z,.54,.15,.57,c)
    box(x-.23,y+.23,z,.15,.57,.57,c)

def steering(x,y,z):
    part('Steering','Руль',-45)
    rod((x+.22,y-.4,z),(x,y,z),.045,NAVY)
    for i in range(12):
        def pt(j):
            a=math.pi*j/6
            return (x+.08*math.sin(a),y+.18*math.sin(a),z+.21*math.cos(a))
        rod(pt(i),pt(i+1),.033,TIRE)
        if i%4==0:
            rod((x,y,z),pt(i),.023,NAVY)

def lamps(x,y):
    part('Lights','Фары',66)
    for s in (-1,1):
        disc(x,y,s*.52,.183,.105,NAVY,(1,0,0))
        disc(x+.06,y,s*.52,.14,.12,'fff89e',(1,0,0))

def beacon(x,y,c=ORANGE):
    part('Beacon','Мигалка',-35)
    box(x,y,0,.32,.12,.76,NAVY)
    for s in (-1,1):
        disc(x,y+.13,s*.21,.156,.22,c if s==1 or c==ORANGE else BLUE,(0,1,0))

def motor(x,y):
    part('Engine','Двигатель',55)
    box(x,y,0,.65,.48,.66,NAVY)
    for i in range(3):
        box(x-.21+.21*i,y+.18,0,.13,.24,.73,METAL,.03)

def bikes(k):
    bike=k=='bike'
    r=.69 if bike else .56
    rod((-1.15,r,0),(-.42,1.51,0),.09,TEAL)
    rod((-1.15,r,0),(-.12,.62,0),.075,TEAL)
    rod((-.12,.62,0),(-.42,1.52,0),.092,TEAL)
    rod((-.12,.62,0),(.89,1.44,0),.105,GOLD)
    rod((.77,1.66,0),(1.15,r,0),.08,NAVY)
    if bike:
        rod((-.42,1.42,0),(.89,1.44,0),.078,TEAL)
        rod((-.42,1.48,0),(-.49,1.77,0),.058,METAL)
    part('Wheels','Колёса',8)
    for x in (-1.15,1.15):
        if bike:
            for i in range(6):
                a=i*math.pi/6
                dx,dy=r*.91*math.cos(a),r*.91*math.sin(a)
                rod((x-dx,r-dy,0),(x+dx,r+dy,0),.023,METAL)
            for i in range(32):
                def rim(j):
                    return (x+(r-.09)*math.cos(j*math.pi/16),r+(r-.09)*math.sin(j*math.pi/16),0)
                a,b=rim(i),rim(i+1)
                shape((Vector(a)+Vector(b))/2,(.092,(Vector(a)-Vector(b)).length+.023),TIRE,0,Vector(a)-Vector(b),12)
            disc(x,r,0,.124,.23,ORANGE)
        else:
            tire(x,r,0,r,.36)
    if k=='moto':
        motor(-.02,.92)
        part('Tank','Бак')
        box(.34,1.45,0,.97,.56,.67,RED,.22)
    if k=='moped':
        part('Cover','Обтекатель')
        box(-.63,1.04,0,1.6,.64,.65,MINT,.24)
        box(.75,1.28,0,.41,1.1,.71,MINT,.19)
    part('Saddle','Седло' if bike else 'Сиденье',-32)
    box(-.5,1.78 if bike else 1.44,0,.69 if bike else 1.26,.21,.56,NAVY)
    part('Handle','Руль',48)
    rod((.77,1.61,0),(.67,1.96,0),.062,METAL)
    rod((.67,1.96,-.54),(.67,1.96,.54),.055,METAL)
    for s in (-1,1):
        rod((.67,1.96,.46*s),(.49,2.01,.71*s),.079,ORANGE)
    if bike:
        part('Pedals','Педали',-12)
        disc(-.12,.62,0,.21,.22,GOLD)
        for s in (-1,1):
            rod((-.12,.62,.14*s),(-.12,.62+.29*s,.18*s),.048,NAVY)
            box(-.12,.62+.29*s,.27*s,.21,.09,.28,ORANGE)
        part('Basket','Корзина',60)
        box(1.19,1.74,0,.62,.52,.78,ORANGE)
        box(1.19,2,0,.68,.11,.84,GOLD)
        box(1.19,2.05,0,.5,.04,.65,'cd5531')
        for s in (-1,1):
            box(1.19,1.75,.39*s,.3,.11,.04,WHITE)
    else:
        part('Lamp','Фара',63)
        disc(1,1.71,0,.245,.31,NAVY,(1,0,0))
        disc(1.17,1.71,0,.19,.09,GOLD,(1,0,0))
        if k=='moto':
            part('Pipe','Выхлоп',-34)
            rod((-1.6,.8,.41),(.2,.52,.41),.112,METAL)
        else:
            part('Case','Кофр',-55)
            box(-1.35,1.65,0,.62,.66,.72,GOLD,.16)
            box(-1.35,1.7,0,.65,.08,.75,NAVY)

def cars(k):
    race=k=='race'
    jeep=k=='jeep'
    c=RED if race else MINT if jeep else BLUE
    wheels(.42 if not jeep else .55,offset=1.34)
    if k=='car':
        part('Gear','Коробка передач',-20)
        box(.18,.84,0,.58,.41,.62,METAL)
        rod((.2,.96,0),(.13,1.25,0),.055,TIRE)
        disc(.13,1.25,0,.105,.15,NAVY)
    if not jeep:
        motor(-1.21 if race else 1.26,.91)
    part('Body','Кузов',-32)
    box(0,.71,0,3.98,.38,1.02 if race else 1.58,c,.15)
    for s in (-1,1):
        box(-.2,.92,.6*s if race else .76*s,1.72,.35 if race else .5,.21,c)
    box(-1.38,1,0,1.17,.43,1 if race else 1.58,c,.18)
    box(1.32,.93,0,1.37,.31 if race else .64,.64 if race else 1.56,c,.15)
    box(1.35,1.09 if race else 1.25,0,1.11,.04,.21,WHITE)
    if not race:
        box(2,.8,0,.1,.24,.52,NAVY)
        box(-1.99,.76,0,.1,.15,1.26,RED)
    part('Seats','Сиденье' if race else 'Сиденья',-15)
    for z in ([0] if race else [-.35,.35]):
        seat(-.26,.99,z)
    steering(.33,1.33,0 if race else .35)
    if race:
        part('Spoilers','Антикрылья',-60)
        box(-1.82,1.46,0,.5,.13,2.13,TIRE)
        box(1.95,.43,0,.44,.17,2,RED)
        for s in (-1,1):
            box(-1.8,1.19,.44*s,.17,.48,.11,WHITE)
            box(-1.82,1.48,s,.53,.42,.12,RED)
        part('Roll','Дуга',-28)
        box(-.76,1.31,0,.44,.75,.49,GOLD,.17)
        part('Badge','Номер',20)
        for s in (-1,1):
            disc(-.17,.92,.73*s,.24,.06,WHITE)
            box(-.17,.92,.78*s,.077,.32,.05,TIRE)
        return
    if not jeep:
        part('Doors','Двери',6)
        for s in (-1,1):
            box(-.11,1.12,.837*s,1.5,.64,.1,c)
            box(-.11,1.62,.8*s,1.43,.5,.08,SKY)
            box(-.49,1.28,.9*s,.28,.085,.045,WHITE)
        box(-.14,1.91,0,1.79,.16,1.72,WHITE)
        box(-.99,1.59,0,.12,.56,1.59,SKY)
    part('Glass','Лобовое стекло',58)
    box(.69,1.56,0,.14,.64,1.61,SKY)
    for s in (-1,1):
        box(.69,1.57,.79*s,.19,.72,.07,c)
    if jeep:
        part('Bars','Дуги',-25)
        for s in (-1,1):
            rod((-.9,1,.68*s),(-.9,1.94,.68*s),.076,NAVY)
            rod((-.9,1.94,.68*s),(.7,1.91,.68*s),.076,NAVY)
        rod((-.9,1.94,-.68),(-.9,1.94,.68),.076,NAVY)
        part('Spare','Запаска',-68)
        disc(-2.04,1.23,0,.48,.28,TIRE,(1,0,0))
        disc(-2.2,1.23,0,.27,.11,WHITE,(1,0,0))
    lamps(1.99,1.01)

def cabin(x,y,c,w=1.28):
    part('Cab','Кабина',48)
    box(x,y,0,w,.74,1.58,c,.14)
    box(x,y+.67,0,w-.12,.82,1.48,SKY,.14)
    for s in (-1,1):
        for j in (-1,1):
            box(x+j*(w/2-.14),y+.68,s*.69,.105,.87,.115,c)
        box(x+w/2,y+.04,s*.55,.08,.23,.33,'fff5ab')
    box(x,y+1.12,0,w+.08,.16,1.65,c)
    box(x+w/2,y-.08,0,.1,.24,.63,NAVY)

def machines(k):
    if k=='digger':
        part('Tracks','Гусеницы',-18)
        for s in (-1,1):
            box(-.41,.32,.72*s,3.01,.64,.41,TIRE,.2)
            for i in range(5):
                disc(-1.51+.55*i,.32,.92*s,.225,.07,METAL)
                disc(-1.51+.55*i,.32,.962*s,.104,.05,NAVY)
        part('Body','Кузов',-45)
        box(-.75,1,0,2.38,.55,1.8,GOLD)
        cabin(-.36,1.43,GOLD,1.15)
        part('Boom','Стрела',12)
        rod((.12,1,0),(.93,2.74,0),.22,ORANGE)
        rod((.55,1,0),(1.04,2.63,0),.07,METAL)
        part('Arm','Рукоять',-16)
        rod((.93,2.74,0),(1.98,.83,0),.156,GOLD)
        disc(.93,2.74,0,.23,.48,NAVY)
        part('Bucket','Ковш',42)
        box(2,.59,0,.35,.76,1.08,NAVY)
        box(1.71,.29,0,.86,.24,1.08,NAVY)
        return
    tractor=k=='tractor'
    if k=='roller':
        part('Wheels','Колёса',-38)
        for s in (-1,1):
            tire(-1.3,.55,.72*s,.55,.43)
    else:
        wheels(.5,.8 if tractor else .51,1.16)
    if tractor or k=='roller':
        if tractor:
            motor(.97,1.18)
        part('Hood','Капот',52)
        box(.43,1.06,0,2.31,.84,1.19,MINT if tractor else GOLD,.18)
        box(1.57,1.13,0,.08,.51,.84,TIRE)
        for i in range(4):
            box(1.62,1.13,-.31+.21*i,.06,.42,.064,METAL)
        cabin(-.87,1.29,MINT if tractor else GOLD)
        if tractor:
            part('Exhaust','Выхлоп',30)
            rod((.64,1,.43),(.64,2.21,.43),.091,TIRE)
            box(.64,2.23,.43,.29,.12,.25,NAVY)
        else:
            part('Fork','Вилка',12)
            for s in (-1,1):
                box(1,.64,s,1.66,.25,.16,ORANGE)
            part('Drum','Валец',47)
            disc(1.51,.64,0,.64,1.78,METAL)
            disc(1.51,.64,0,.42,1.89,GOLD)
        beacon(-.87,2.54)
    else:
        part('Body','Кузов',-45)
        box(-.58,.96,0,2.43,.73,1.6,ORANGE,.19)
        cabin(-.33,1.27,GOLD)
        part('Mast','Мачта',60)
        for s in (-1,1):
            box(1.61,1.35,.49*s,.2,2.49,.18,NAVY)
        box(1.61,2.54,0,.23,.17,1.24,NAVY)
        part('Forks','Вилы',24)
        for s in (-1,1):
            box(2.12,.28,.49*s,1.24,.13,.2,METAL)
            box(1.75,.59,.49*s,.13,.66,.2,METAL)
        beacon(-.33,2.54)

def trucks(k):
    c=dict(medic=WHITE,fire=RED,garbage=TEAL,crane=GOLD,tipper=ORANGE,bus=GOLD)[k]
    wheels(.48,offset=1.55)
    if k=='bus':
        part('Body','Кузов',-36)
        box(0,1.34,0,4.62,1.66,1.72,GOLD,.19)
        box(0,2.16,0,4.44,.14,1.65,WHITE)
        part('Windows','Окна',7)
        for s in (-1,1):
            for i in range(4):
                box(-1.74+.78*i,1.65,.85*s,.69,.66,.085,NAVY)
                box(-1.74+.78*i,1.68,.884*s,.6,.54,.049,SKY)
        part('Doors','Двери',-10)
        for s in (-1,1):
            for x in (1.29,1.76):
                box(x,1.31,.86*s,.46,1.42,.09,NAVY)
                box(x,1.58,.91*s,.36,.78,.08,SKY)
        part('Glass','Стекло',63)
        box(2.29,1.65,0,.12,.71,1.54,SKY)
        lamps(2.31,.96)
        return
    cabin(1.54,.99,c)
    if k=='crane':
        part('Deck','Платформа',-56)
        box(-.69,1.07,0,2.94,.56,1.66,GOLD)
        box(-1.31,1.61,0,1.28,.88,1.38,ORANGE)
        part('Boom','Стрела',5)
        rod((-1.4,1.92,0),(1.14,3.11,0),.235,GOLD)
        rod((1.14,3.11,0),(2.79,3.89,0),.137,METAL)
        part('Hook','Крюк',-18)
        rod((2.79,3.89,0),(2.79,2.21,0),.037,TIRE)
        box(2.79,2.21,0,.31,.39,.39,ORANGE)
        rod((2.79,2.13,0),(2.79,1.77,0),.067,TIRE)
        rod((2.79,1.77,0),(2.54,1.91,0),.067,TIRE)
    elif k=='tipper':
        part('Bed','Кузов',-32)
        box(-.68,1.21,0,3.11,.26,1.81,GOLD)
        for s in (-1,1):
            box(-.68,1.57,.86*s,3.13,.91,.16,GOLD)
            for i in range(4):
                box(-1.87+i*.76,1.59,.96*s,.115,.74,.08,ORANGE)
        part('Gate','Борт',-64)
        box(-2.2,1.61,0,.16,.91,1.89,ORANGE)
        part('Lift','Гидроцилиндр',-17)
        rod((-.99,.73,.83),(.44,1.18,.83),.09,METAL)
        lamps(2.22,1.03)
        return
    else:
        part('Box','Кузов',-32)
        box(-.65,1.56,0,2.97,1.69,1.78,c,.19)
        if k=='medic':
            part('Windows','Окна',-55)
            for s in (-1,1):
                box(-.66,1.23,.886*s,2.86,.19,.05,RED)
                box(-1.58,1.86,.88*s,.68,.66,.096,SKY)
            part('Emblem','Эмблема',5)
            for s in (-1,1):
                box(-.21,1.85,.89*s,.26,.81,.049,RED)
                box(-.21,1.85,.89*s,.81,.26,.05,RED)
        elif k=='fire':
            part('Doors','Отсеки',6)
            for s in (-1,1):
                for i in range(3):
                    box(-1.54+.89*i,1.54,.88*s,.77,1.04,.095,METAL)
                    box(-1.54+.89*i,1.19,.941*s,.36,.086,.041,NAVY)
            part('Ladder','Лестница',-35)
            for s in (-1,1):
                box(0,2.54,.48*s,4.32,.19,.14,WHITE)
            for i in range(10):
                box(-1.97+i*.432,2.54,0,.11,.11,.93,WHITE)
        else:
            part('Hopper','Бункер',-65)
            box(-2.11,1.43,0,.61,1.63,1.74,MINT,.2)
            for s in (-1,1):
                box(-.63,1.61,.91*s,2.31,.29,.06,WHITE)
            part('Lift','Подъёмник',-43)
            for s in (-1,1):
                rod((-2.08,1.64,.85*s),(-2.67,.66,.85*s),.1,NAVY)
            box(-2.6,.64,0,.26,.29,1.91,GOLD)
    beacon(1.54,2.21,RED if k in ('fire','medic') else ORANGE)

def special(k):
    if k=='boat':
        part('Hull','Корпус',-39)
        box(-.21,.62,0,3.68,.74,1.77,BLUE,.31)
        box(-.17,.92,0,3.95,.28,1.84,WHITE)
        box(1.54,.82,0,1,.51,1.41,BLUE,.23)
        for s in (-1,1):
            box(-.34,1.11,.84*s,3.51,.29,.17,RED)
        part('Seats','Сиденья',-12)
        for s in (-1,1):
            seat(-.38,1.13,.37*s,ORANGE)
        part('Dash','Приборная панель',-50)
        box(.57,1.28,0,.5,.5,1.47,NAVY)
        for i in range(3):
            disc(.31,1.38,-.44+i*.39,.115,.056,WHITE,(1,0,0))
        steering(.12,1.58,.33)
        part('Glass','Стекло',45)
        box(.81,1.65,0,.15,.61,1.66,SKY)
        part('Engine','Мотор',-56)
        box(-2.18,.96,0,.59,1.15,.66,TIRE,.16)
        box(-2.18,1.27,0,.62,.34,.7,RED)
        part('Prop','Винт',-76)
        disc(-2.42,.39,0,.13,.35,GOLD,(1,0,0))
        box(-2.57,.39,0,.13,.71,.18,METAL)
        box(-2.57,.39,0,.13,.18,.71,METAL)
    elif k=='plane':
        part('Gear','Шасси',-15)
        for s in (-1,1):
            rod((.61,.87,0),(.61,.26,.66*s),.063,METAL)
            tire(.61,.26,.66*s,.26,.18)
        tire(-1.54,.23,0,.23,.21)
        part('Body','Фюзеляж',29)
        disc(.17,1.1,0,.57,2.94,GOLD,(1,0,0),.24)
        disc(-1.33,1.11,0,.33,1.58,GOLD,(1,0,0),.12)
        part('Wings','Крылья',58)
        box(.12,1,0,1.21,.21,5.2,RED)
        for s in (-1,1):
            box(.12,1.01,2.19*s,1.22,.216,.23,WHITE)
        part('Tail','Хвост',-41)
        box(-1.83,1.47,0,.69,1.16,.19,RED)
        box(-1.78,1.29,0,.74,.15,2.03,RED)
        part('Canopy','Фонарь кабины',-12)
        box(.12,1.64,0,1.27,.68,.85,SKY,.29)
        part('Prop','Винт',67)
        disc(1.71,1.1,0,.25,.43,RED,(1,0,0))
        box(1.73,1.1,0,.13,2,.19,NAVY)
        box(1.73,1.1,0,.13,.19,2,NAVY)
    else:
        part('Skids','Полозья',-25)
        for s in (-1,1):
            rod((-1.03,.12,.69*s),(1.62,.12,.69*s),.088,NAVY)
            for x in (-.6,1.08):
                rod((x,.12,.69*s),(x,.83,.39*s),.069,METAL)
        part('Body','Корпус',18)
        box(.19,1.31,0,2.43,1.69,1.56,RED,.65)
        for s in (-1,1):
            box(.07,1.06,.77*s,1.19,.15,.04,WHITE)
            box(.02,1.56,.74*s,.6,.6,.1,SKY)
        part('Glass','Стекло',57)
        box(1.21,1.46,0,.94,1.19,1.49,SKY,.4)
        part('Tail','Хвост',-32)
        rod((-.69,1.43,0),(-2.74,1.79,0),.19,GOLD)
        box(-2.74,1.85,0,.43,1.14,.19,RED)
        part('Fan','Хвостовой винт',-8)
        box(-2.74,1.87,.21,.17,1.37,.11,NAVY)
        box(-2.74,1.87,.21,1.37,.17,.11,NAVY)
        disc(-2.74,1.87,.23,.145,.22,WHITE)
        part('Rotor','Несущий винт',43)
        disc(.15,2.29,0,.13,.46,METAL,(0,1,0))
        box(.15,2.54,0,4.62,.096,.27,TIRE)
        box(.15,2.54,0,.27,.096,4.62,TIRE)
        disc(.15,2.62,0,.21,.16,GOLD,(0,1,0))

UP = (0,1,0)
NOSE = (1,0,0)

def turned(center, axis, rings, color):
    # Revolve a profile around an arbitrary local axis, with closed end caps.
    rot = Vector((0,0,1)).rotation_difference(xyz(axis).normalized())
    points, faces = [], []
    sides = 32
    for height, radius in rings:
        for i in range(sides):
            a = math.tau*i/sides
            local = Vector((radius*math.cos(a),radius*math.sin(a),height))
            points.append(tuple(xyz(center) + rot @ local))
    end = len(points)-sides
    for i in range(sides):
        j = (i+1)%sides
        for offset in range(0,end,sides):
            a,b = offset+i,offset+j
            faces.extend([(a,b,b+sides),(a,b+sides,a+sides)])
        if 0<i<sides-1:
            faces.extend([(0,j,i),(end,end+i,end+j)])
    pieces[active].append((points,faces,color))


def scooter():
    box(-.1,.29,0,2.38,.13,.34,TEAL)
    rod((.91,.27,0),(1.13,.62,0),.09,TEAL)
    rod((1.13,.62,0),(1.22,.29,0),.055,NAVY)
    part('Rollers','Колёса',8)
    for x in (-1.24,1.22):
        tire(x,.28,0,.28,.18,ORANGE)
    part('Deck','Площадка для ног',-30)
    box(-.15,.415,0,1.95,.15,.57,GOLD)
    for x in (-.71,-.43,-.15,.13,.41):
        box(x,.49,0,.095,.03,.43,ORANGE)
    part('Brake','Тормоз',-63)
    rod((-1.03,.54,0),(-1.48,.65,0),.068,NAVY)
    box(-1.34,.66,0,.49,.11,.31,RED)
    part('Column','Рулевая стойка',53)
    rod((1.14,.55,0),(.92,1.96,0),.085,TEAL)
    rod((.94,1.88,0),(.87,2.23,0),.067,METAL)
    part('Handle','Руль',-23)
    rod((.87,2.23,-.71),(.87,2.23,.71),.06,NAVY)
    for s in (-1,1):
        rod((.87,2.23,s*.37),(.87,2.23,s*.73),.095,ORANGE)
    part('Bell','Звонок',64)
    disc(.87,2.34,.24,.14,.18,GOLD,UP,.065)
    box(.8,2.31,.38,.16,.07,.15,NAVY)


def mixer():
    box(0,.66,0,4.35,.31,1.34,NAVY)
    wheels(.5,offset=1.53)
    cabin(1.54,1.09,TEAL)
    part('Cradle','Опоры барабана',-30)
    for x,y in [(-1.76,1.24),(.48,1.06)]:
        box(x,y,0,.32,2*(y-.74),1.2,ORANGE)
    part('Drum','Барабан',10)
    p = Vector((-.69,1.75,0))
    axis = Vector((1,-.28,0)).normalized()
    turned(p,axis,[(-1.5,.4),(-1.43,.44),(-.57,.91),(-.34,.96),(.54,.96),(.83,.86),(1.39,.33)],WHITE)
    for off,r in [(-.39,.97),(.25,.97)]:
        turned(p,axis,[(off,r),(off+.24,r)],BLUE)
    disc(*(p-axis*1.52),.47,.15,TEAL,axis)
    disc(*(p-axis*1.61),.35,.05,NAVY,axis)
    part('Chute','Лоток',-65)
    rod((-2.08,1.82,0),(-2.87,.86,0),.18,GOLD)
    box(-2.1,1.89,0,.6,.21,.69,GOLD)
    part('Beacon','Мигалка',24)
    disc(1.54,2.38,0,.17,.22,ORANGE,UP)


def vacuum():
    disc(0,.36,0,1.41,.2,NAVY,UP,.08)
    part('Wheels','Колёсики',-24)
    for s in (-1,1):
        tire(-.38,.21,s*.96,.21,.31)
    disc(.98,.19,0,.16,.22,TIRE)
    part('Brush','Щётки',58)
    for s in (-1,1):
        for i in range(3):
            a=i*math.tau/3 + .62
            rod((.95,.13,s*.9),(.95+.69*math.cos(a),.13,s*(.9+.69*math.sin(a))),.066,ORANGE)
        disc(.95,.14,s*.9,.18,.18,GOLD,UP)
    part('Housing','Корпус',-40)
    disc(0,.59,0,1.49,.47,TEAL,UP,.13)
    disc(0,.75,0,1.49,.08,WHITE,UP)
    part('Cover','Крышка',35)
    disc(0,.81,0,1.42,.16,WHITE,UP,.06)
    disc(.56,.91,0,.14,.042,MINT,UP)
    part('Bumper','Бампер',63)
    box(1.4,.59,0,.24,.39,1.24,NAVY,.11)
    for s in (-1,1):
        disc(1.53,.61,.29*s,.083,.05,SKY,NOSE)
    part('Scanner','Датчик',-10)
    disc(-.4,.95,0,.45,.19,NAVY,UP)
    disc(-.4,1.07,0,.45,.11,ORANGE,UP)
    disc(-.4,1.16,0,.42,.13,WHITE,UP)


def dozer():
    box(-.31,.72,0,3.21,.38,1.13,NAVY)
    part('Tracks','Гусеницы',5)
    for s in (-1,1):
        box(-.33,.44,s*.8,3.31,.87,.61,TIRE,.26)
        for i in range(5):
            disc(-1.58+.62*i,.43,s*1.09,.29,.12,GOLD)
            disc(-1.58+.62*i,.43,s*1.16,.135,.05,NAVY)
        for i in range(11):
            box(-1.73+.28*i,.87,s*.8,.15,.065,.63,NAVY)
    cabin(-1.03,1.37,GOLD)
    part('Hood','Капот',52)
    box(.41,1.31,0,1.65,.91,1.33,GOLD,.14)
    box(1.23,1.31,0,.09,.63,1.02,NAVY)
    for i in range(4):
        box(1.29,1.1+i*.14,0,.044,.046,.88,METAL)
    part('Pipe','Выхлопная труба',-21)
    disc(.28,2.02,.37,.09,.72,TIRE,UP)
    disc(.28,2.38,.37,.14,.11,METAL,UP)
    part('Lift','Подъёмники',-30)
    for s in (-1,1):
        rod((-.32,.45,1.29*s),(1.81,.59,1.29*s),.104,ORANGE)
        rod((.53,1.59,.66*s),(1.8,.91,1.12*s),.076,METAL)
    part('Blade','Отвал',61)
    box(1.91,.79,0,.26,1.42,3.01,GOLD,.11)
    box(2.07,.23,0,.34,.26,3.1,METAL)
    for s in (-1,1):
        box(2.03,.87,1.45*s,.43,1.21,.13,ORANGE)


def train():
    box(0,.79,0,4.11,.26,1.48,RED)
    part('Wheels','Колёса',7)
    for s in (-1,1):
        for x,r in [(-1.23,.64),(.14,.64),(1.31,.43)]:
            disc(x,r,.76*s,r,.3,TIRE)
            disc(x,r,.91*s,r*.83,.1,RED)
            disc(x,r,.99*s,r*.34,.08,GOLD)
    part('Rods','Шатуны',-13)
    for s in (-1,1):
        rod((-1.23,.6,1.08*s),(.14,.6,1.08*s),.094,METAL)
        rod((.14,.6,1.08*s),(1.31,.43,1.08*s),.072,METAL)
    part('Cab','Кабина',-38)
    box(-1.29,1.45,0,1.34,1.01,1.59,BLUE)
    box(-1.29,2.22,0,1.2,.89,1.47,SKY)
    for s in (-1,1):
        for x in (-1.83,-.75):
            box(x,2.19,s*.7,.16,.94,.18,BLUE)
    box(-1.29,2.72,0,1.67,.24,1.92,RED)
    part('Boiler','Котёл',30)
    disc(.57,1.54,0,.68,2.54,BLUE,NOSE,.1)
    for x in (-.39,.56,1.68):
        disc(x,1.54,0,.703,.109,GOLD,NOSE)
    disc(1.86,1.54,0,.62,.18,NAVY,NOSE)
    part('Chimney','Дымовая труба',-18)
    turned((1.18,2.13,0),UP,[(0,.2),(.43,.2),(.74,.37),(.82,.37)],TIRE)
    disc(1.18,2.96,0,.41,.13,RED,UP)
    part('Light','Фонарь',65)
    disc(2.01,1.54,0,.32,.15,RED,NOSE)
    disc(2.11,1.54,0,.245,.09,'fff7a4',NOSE)
    part('Whistle','Свисток',-45)
    disc(-.12,2.34,0,.18,.42,GOLD,UP)
    disc(-.12,2.56,0,.22,.11,ORANGE,UP)


def scraper():
    box(.06,.68,0,5.01,.26,1.01,NAVY)
    part('Wheels','Колёса',14)
    for s in (-1,1):
        for x in (-2.03,2.06):
            tire(x,.64,s*.89,.64,.51,GOLD)
    part('Tractor','Тягач',50)
    box(2.03,1.25,0,1.53,.69,1.59,GOLD)
    box(2.81,1.26,0,.1,.36,1.22,TIRE)
    cabin(1.85,1.66,ORANGE,1.01)
    part('Bowl','Ковш для грунта',-20)
    box(-.61,.78,0,2.81,.27,1.96,ORANGE)
    for s in (-1,1):
        box(-.52,1.28,.92*s,2.39,1,.19,GOLD)
        for x in (-1.21,-.69,-.17):
            box(x,1.21,1.02*s,.12,.71,.08,ORANGE)
    part('Gate','Задняя стенка',-58)
    box(-1.71,1.32,0,.22,1.14,1.76,GOLD)
    box(-2.06,1.31,0,.7,.41,1.42,ORANGE)
    part('Edge','Срезающая кромка',30)
    box(.74,.48,0,.32,.66,1.94,METAL)
    box(.91,.21,0,.36,.15,1.99,NAVY)
    part('Neck','Сцепка',-38)
    for s in (-1,1):
        rod((.15,1.31,.87*s),(.89,2.09,.47*s),.1,ORANGE)
        rod((.89,2.09,.47*s),(1.56,1.29,.49*s),.11,NAVY)
        disc(.16,1.32,1.04*s,.162,.13,METAL)
    beacon(1.84,2.9)

def combine():
    box(-.41,.84,0,3.47,.31,1.34,NAVY)
    part('Wheels','Колёса',-19)
    for s in (-1,1):
        tire(-1.61,.48,.85*s,.48,.42,GOLD)
        tire(.56,.78,.92*s,.78,.53,GOLD)
    part('Hopper','Зерновой бункер',-46)
    box(-1.11,1.58,0,2.13,1.35,1.69,MINT,.16)
    box(-1.08,2.27,0,2.23,.23,1.83,'59ae37')
    box(-1.06,2.4,0,1.88,.08,1.47,GOLD)
    cabin(.57,1.68,MINT)
    part('Spout','Выгрузная труба',-20)
    rod((-.81,1.81,.7),(-1.31,2.49,1.13),.139,TEAL)
    rod((-1.31,2.49,1.13),(-2.31,2.51,1.78),.14,TEAL)
    rod((-2.31,2.51,1.78),(-2.4,2.17,1.83),.17,TIRE)
    part('Header','Жатка',50)
    box(1.82,.38,0,1.18,.24,3.64,RED)
    for s in (-1,1):
        box(1.81,.61,1.79*s,1.35,.61,.16,RED)
        rod((.29,.88,s*.43),(1.85,.38,s*1.03),.12,METAL)
    part('Reel','Мотовило',65)
    disc(1.99,.89,0,.115,3.57,GOLD)
    for i in range(5):
        a=i*math.tau/5
        x,y=1.99+.43*math.cos(a),.89+.43*math.sin(a)
        disc(x,y,0,.048,3.49,GOLD,b=.01)
        for z in (-1.52,0,1.52):
            rod((1.99,.89,z),(x,y,z),.05,ORANGE)
    beacon(.59,2.95)


def submarine():
    disc(0,1.14,0,.24,3.81,NAVY,NOSE)
    part('Hull','Корпус',-24)
    turned((0,1.14,0),NOSE,[(-2.2,.19),(-1.74,.47),(-1.09,.79),(-.57,.9),
        (.88,.9),(1.36,.82),(1.7,.64),(1.94,.39),(2.03,.15),(2.04,.05)],GOLD)
    part('Tower','Рубка',37)
    box(.02,2.13,0,1.16,.71,.83,TEAL,.23)
    box(.02,2.42,0,1.26,.14,.87,RED)
    part('Scope','Перископ',-16)
    rod((.04,2.41,0),(.04,3.01,0),.108,NAVY)
    rod((-.04,2.99,0),(.44,2.99,0),.13,NAVY)
    disc(.46,2.99,0,.158,.09,SKY,NOSE)
    part('Windows','Иллюминаторы',6)
    for s in (-1,1):
        for x in (-.74,.02,.78):
            disc(x,1.18,.85*s,.315,.16,TEAL)
            disc(x,1.18,.94*s,.246,.09,NAVY)
            disc(x,1.18,1.01*s,.195,.07,SKY)
            disc(x+.06,1.25,1.05*s,.062,.025,WHITE)
    part('Fins','Рули глубины',-46)
    box(-1.83,1.16,0,.62,.18,2.46,RED)
    box(-1.84,1.26,0,.59,1.76,.18,RED)
    part('Propeller','Винт',-73)
    disc(-2.32,1.14,0,.17,.46,NAVY,NOSE)
    for i in range(4):
        a=i*math.pi/2+.5
        rod((-2.4,1.14,0),(-2.4,1.14+.62*math.cos(a),.62*math.sin(a)),.12,TEAL)
    part('Searchlight','Прожектор',62)
    disc(2,1.14,0,.31,.25,TEAL,NOSE)
    disc(2.15,1.14,0,.25,.12,WHITE,NOSE)


def rover():
    box(0,.92,0,2.87,.24,1.46,NAVY)
    part('Legs','Подвеска',-23)
    for s in (-1,1):
        for x in (-1.56,0,1.56):
            rod((x*.65,1.03,.63*s),(x,.46,1.27*s),.073,METAL)
            rod((x*.54,.86,.7*s),(x,.46,1.05*s),.06,ORANGE)
    part('Wheels','Шесть колёс',9)
    for s in (-1,1):
        for x in (-1.56,0,1.56):
            tire(x,.46,1.29*s,.46,.39,ORANGE)
    part('Core','Научный модуль',40)
    box(0,1.27,0,2.76,.58,1.64,WHITE)
    box(0,1.27,0,2.79,.16,1.67,ORANGE)
    part('Panels','Солнечные батареи',-42)
    for s in (-1,1):
        box(-.47,1.62,1.34*s,1.82,.14,1.48,METAL)
        for i in range(4):
            for j in range(3):
                box(-1.1+.42*i,1.71,(.91+.43*j)*s,.393,.07,.402,BLUE,.016)
    part('Camera','Камера',55)
    disc(.77,1.95,0,.11,1.13,NAVY,UP)
    box(.77,2.46,0,.59,.53,1.41,WHITE)
    for s in (-1,1):
        disc(1.06,2.46,.36*s,.226,.21,TIRE,NOSE)
        disc(1.18,2.46,.36*s,.152,.08,SKY,NOSE)
    part('Antenna','Антенна',-31)
    rod((-.79,1.46,0),(-.79,2.19,0),.059,METAL)
    turned((-.79,2.19,0),(-.61,.72,.26),[(-.21,.1),(-.08,.38),(.12,.58),(.17,.58)],GOLD)
    rod((-.79,2.19,0),(-1.12,2.58,.13),.052,NAVY)
    part('Probe','Манипулятор',35)
    rod((1.19,1.17,.54),(1.85,1.79,.66),.092,ORANGE)
    rod((1.85,1.79,.66),(2.41,.98,.69),.087,NAVY)
    disc(1.85,1.79,.66,.17,.34,METAL)
    box(2.42,.88,.69,.34,.29,.43,ORANGE)


def rocket():
    disc(0,2.15,0,.25,3.38,METAL,UP)
    disc(0,.66,0,.78,.23,NAVY,UP)
    part('Engine','Двигатель',-48)
    turned((0,.48,0),UP,[(-.44,.63),(-.33,.63),(.04,.37),(.16,.42)],TIRE)
    disc(0,.17,0,.64,.13,ORANGE,UP)
    part('Shell','Корпус',-20)
    turned((0,0,0),UP,[(.68,.78),(1.15,.88),(2.86,.88),(3.42,.81),(3.8,.7)],WHITE)
    disc(0,1.23,0,.89,.24,BLUE,UP)
    disc(0,3.52,0,.81,.19,TEAL,UP)
    part('Capsule','Носовой обтекатель',32)
    turned((0,3.76,0),UP,[(0,.73),(.32,.65),(.64,.5),(.99,.26),(1.18,.06),(1.19,.02)],RED)
    part('Fins','Стабилизаторы',-36)
    for i in range(3):
        a=math.tau*i/3+.21
        x,z=math.cos(a),math.sin(a)
        rod((x*.66,1.94,z*.66),(x*1.39,.51,z*1.39),.25,RED)
        disc(x*1.39,.35,z*1.39,.27,.54,RED,UP,.08)
        disc(x*1.39,.09,z*1.39,.29,.17,NAVY,UP)
    part('Window','Иллюминатор',15)
    for s in (-1,1):
        disc(0,2.56,.84*s,.498,.18,BLUE)
        disc(0,2.56,.96*s,.394,.11,NAVY)
        disc(0,2.56,1.03*s,.324,.08,SKY)
        disc(.09,2.67,1.08*s,.099,.03,WHITE)
    part('Hatch','Люк',72)
    box(.84,2.32,0,.18,1.26,.91,TEAL,.08)
    box(.94,2.32,0,.09,1.01,.68,WHITE)
    box(1,2.28,.17,.11,.08,.23,ORANGE)


ADDITIONS = [
    ('scooter','Самокат',scooter),
    ('mixer','Бетономешалка',mixer),
    ('vacuum','Робот-пылесос',vacuum),
    ('dozer','Бульдозер',dozer),
    ('train','Паровоз',train),
    ('scraper','Скрепер',scraper),
    ('combine','Комбайн',combine),
    ('sub','Подводная лодка',submarine),
    ('rover','Луноход',rover),
    ('rocket','Космическая ракета',rocket),
]


def thumbnail(groups):
    # Orthographic z-buffer. Supersample before packing the atlas.
    side=320
    rgb=np.zeros((side,side,4),dtype=np.uint8)
    depth=np.full((side,side),-1e8)
    a,b=.57,.34
    sa,ca,sb,cb=math.sin(a),math.cos(a),math.sin(b),math.cos(b)
    mat=np.array([[ca,sa,0],[sa*sb,-ca*sb,-cb],[sa*cb,-ca*cb,sb]])
    allpts=np.array([p for group in groups for pts,_,_ in group for p in pts])@mat.T
    mid=(allpts.min(0)+allpts.max(0))/2
    scale=(side-22)/np.ptp(allpts[:,:2],0).max()
    for group in groups:
        for pts,faces,col in group:
            verts=(np.array(pts)@mat.T-mid)*scale+[side/2,side/2,0]
            base=np.array(list(bytes.fromhex(col)))
            tri=verts[faces]
            norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
            mask=norm[:,2]<-.00001
            for (p,q,r),n in zip(tri[mask],norm[mask]):
                x,y,z=p
                l,h=int(min(x,q[0],r[0])),int(max(x,q[0],r[0]))+1
                t,u=int(min(y,q[1],r[1])),int(max(y,q[1],r[1]))+1
                X=np.arange(l,h)-x
                Y=np.arange(t,u)[:,None]-y
                i=(X*(r[1]-y)-Y*(r[0]-x))/n[2]
                j=(Y*(q[0]-x)-X*(q[1]-y))/n[2]
                d=z+i*(q[2]-z)+j*(r[2]-z)
                pick=(i>=-.00001)&(j>=-.00001)&(i+j<=1.00001)&(d>depth[t:u,l:h])
                depth[t:u,l:h][pick]=d[pick]
                light=max(0,n@[.36,.74,-.56]/np.linalg.norm(n))
                rgb[t:u,l:h][pick]=[*np.minimum(255,base*(.68+.4*light)+light**8*26),255]
    tiles.append(rgb.reshape(160,2,160,2,4).mean((1,3)).astype(np.uint8))
    return tile_base+len(tiles)-1

def pack(filename):
    img=np.zeros((((len(tiles)+11)//12)*160,1920,4),dtype=np.uint8)
    for i,tile in enumerate(tiles):
        x,y=i%12*160,i//12*160
        img[y:y+160,x:x+160]=tile
    def chunk(key,payload):
        return struct.pack('>I',len(payload))+key+payload+struct.pack('>I',zlib.crc32(key+payload))
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',1920,len(img),8,6,0,0,0))
    png+=chunk(b'IDAT',zlib.compress(b''.join(b'\0'+row.tobytes() for row in img)))
    (OUT/filename).write_bytes(png+chunk(b'IEND',b''))

def export():
    for key,group in pieces.items():
        vertices,faces,colors=[],[],[]
        for pts,tris,color in group:
            start=len(vertices)
            vertices.extend(pts)
            faces.extend(tuple(i+start for i in tri) for tri in tris)
            colors.extend([tuple(v/255 for v in bytes.fromhex(color))+(1,)]*len(pts))
        pivot=Vector((np.min(vertices,axis=0)+np.max(vertices,axis=0))*.5)
        mesh=bpy.data.meshes.new(key)
        mesh.from_pydata([Vector(p)-pivot for p in vertices],[],faces)
        attr=mesh.color_attributes.new(name='Color',type='BYTE_COLOR',domain='POINT')
        for v,c in zip(attr.data,colors):
            v.color_srgb=c
        obj=bpy.data.objects.new(key,mesh)
        bpy.context.collection.objects.link(obj)
        obj.location=pivot
    bpy.ops.export_scene.gltf(filepath=str(OUT/(current['Id']+'.glb')),export_materials='NONE',
                              export_vertex_color='ACTIVE',export_normals=True,export_yup=True)
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj,do_unlink=True)
    current['Tile']=thumbnail(list(pieces.values()))
    for p in current['Parts']:
        p['Tile']=thumbnail([pieces[p['Id']]])
    catalog.append(current)

ORIGINAL = [["bike","Велосипед"],["moto","Мотоцикл"],["moped","Мопед"],["car","Легковая машина"],["tractor","Трактор"],["loader","Погрузчик"],["digger","Экскаватор"],["crane","Автокран"],["heli","Вертолёт"],["boat","Катер"],["plane","Самолёт"],["roller","Каток"],["garbage","Мусоровоз"],["tipper","Самосвал"],["bus","Автобус"],["medic","Скорая помощь"],["fire","Пожарная машина"],["jeep","Внедорожник"],["race","Гоночная машина"]]
tile_base = 0
extra_only = '--extra' in sys.argv
if extra_only:
    catalog = json.loads((OUT/'catalog.json').read_text(encoding='utf8'))[:len(ORIGINAL)]
    assert [[v['Id'],v['Name']] for v in catalog] == ORIGINAL

for k,name in ([] if extra_only else ORIGINAL):
    print('Creating',k,flush=True)
    pieces={}
    current=dict(Id=k,Name=name,Parts=[])
    part('Frame')
    if k in ('bike','moto','moped'):
        bikes(k)
    elif k in ('boat','plane','heli'):
        box(0,.62 if k!='boat' else .31,0,2.52,.23,.81,NAVY)
        special(k)
    else:
        truck=k in ('crane','tipper','garbage','medic','fire','bus')
        box(-.32 if k=='digger' else 0,.63,0,4.36 if truck else 3.24,.27,1.31 if truck else .98,NAVY)
        if k not in ('digger','roller'):
            offset = 1.55 if truck else 1.16 if k in ('tractor','loader') else 1.34
            for x in (-offset,offset):
                y = .48 if truck else .55 if k=='jeep' else .42 if k in ('car','race') else .8 if k=='tractor' and x<0 else .5
                disc(x,y,0,.13,1.78,METAL)
        if truck:
            trucks(k)
        elif k in ('tractor','loader','digger','roller'):
            machines(k)
        else:
            cars(k)
    export()
if not extra_only:
    pack('cards.png')

# Each atlas contains up to 12 x 12 cards. Preserve the published tile IDs.
tile_base = 144
tiles.clear()
for k,name,build in ADDITIONS:
    print('Creating',k,flush=True)
    pieces={}
    current=dict(Id=k,Name=name,Parts=[])
    part('Frame')
    build()
    export()
assert len(tiles) <= 144
pack('extra.png')
(OUT/'catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf8')
