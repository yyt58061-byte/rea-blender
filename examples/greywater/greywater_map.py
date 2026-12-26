"""Greywater Crossing, an original environment map. Run in an isolated Blender scene."""
import bpy
import math
import random
from mathutils import Vector, Matrix, Euler, noise


def build(scene):
    rng = random.Random(814)
    collections = {}
    for label in ("Landscape", "Water and bridge", "Village", "Street details", "Vegetation", "Cameras and light"):
        col = bpy.data.collections.new(label)
        scene.collection.children.link(col)
        collections[label] = col

    def linear(h):
        c = [int(h[i:i+2],16)/255 for i in (0,2,4)]
        return tuple(v/12.92 if v < .04045 else ((v+.055)/1.055)**2.4 for v in c)+(1,)

    def mat(name, lo, hi=None, scale=2, rough=.75, metal=0, bump=.025, stretch=(1,1,1), grain_attribute=False):
        m=bpy.data.materials.new(name)
        m.diffuse_color=linear(lo)
        m.use_nodes=True
        n,l=m.node_tree.nodes,m.node_tree.links
        p=next(v for v in n if v.type=="BSDF_PRINCIPLED")
        p.inputs["Base Color"].default_value=linear(lo)
        p.inputs["Roughness"].default_value=rough
        p.inputs["Metallic"].default_value=metal
        if hi:
            coord=n.new("ShaderNodeAttribute" if grain_attribute else "ShaderNodeTexCoord")
            if grain_attribute: coord.attribute_name="grain_coord"
            mul=n.new("ShaderNodeVectorMath"); mul.operation="MULTIPLY"
            mul.inputs[1].default_value=stretch
            l.new(coord.outputs["Vector" if grain_attribute else "Object"],mul.inputs[0])
            tex=n.new("ShaderNodeTexNoise")
            tex.inputs["Scale"].default_value=scale
            tex.inputs["Detail"].default_value=4
            tex.inputs["Roughness"].default_value=.7
            l.new(mul.outputs["Vector"],tex.inputs["Vector"])
            ramp=n.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position=.19
            ramp.color_ramp.elements[0].color=linear(lo)
            ramp.color_ramp.elements[1].position=.81
            ramp.color_ramp.elements[1].color=linear(hi)
            l.new(tex.outputs["Fac"],ramp.inputs["Fac"])
            l.new(ramp.outputs["Color"],p.inputs["Base Color"])
            if bump:
                b=n.new("ShaderNodeBump")
                b.inputs["Strength"].default_value=.22
                b.inputs["Distance"].default_value=bump
                l.new(tex.outputs["Fac"],b.inputs["Height"])
                l.new(b.outputs["Normal"],p.inputs["Normal"])
        return m

    turf=mat("Valley / grass, loam and moss","344a31","788455",.65,.94,bump=.10)
    gravel=mat("Compacted limestone and earth","615746","958367",3,.93,bump=.05)
    stone=[mat("Weathered stone "+str(i),a,b,5,.88,bump=.065) for i,(a,b) in enumerate([
        ("494b46","79796c"),("535449","868472"),("404944","6c7568"),("5c5b50","8c8776")])]
    wood=[mat("Aged cedar "+str(i),a,b,3,.82,bump=.035,stretch=(.55,9,12),grain_attribute=True) for i,(a,b) in enumerate([
        ("443124","796047"),("4f3828","8b6948"),("3d3026","70533a")])]
    roof=[mat("Slate "+str(i),a,b,6,.73,bump=.032) for i,(a,b) in enumerate([
        ("303e40","536466"),("354245","5b6a68"),("303a3e","505b5c"),("394442","626c62")])]
    shingles=[mat("Split cedar roof "+str(i),a,b,4,.87,bump=.045,stretch=(2,.7,1))
        for i,(a,b) in enumerate([("473e31","70644c"),("504638","776a51"),("493f35","685e49"),("574c3b","80715a")])]
    clay=[mat("Weathered clay "+str(i),a,b,5,.82,bump=.03)
        for i,(a,b) in enumerate([("563c32","845742"),("624435","905b43"),("563c30","79513e"),("654939","90674e")])]
    plaster=mat("Lime plaster","86795f","baac8e",4,.9,bump=.04)
    iron=mat("Oxidized iron","303b3b","505a54",8,.52,.65,.018)
    dark=mat("Interior shadow","292c27",rough=.95)
    glass=mat("Old window glass","394e50","607472",7,.22,.35,.004)
    moss=mat("Damp moss","344b2f","687948",12,.97,bump=.055)
    lampglass=mat("Warm lamp glass","b38345",rough=.32)
    lamp_shader=next(n for n in lampglass.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    lamp_shader.inputs["Emission Color"].default_value=linear("ffbc68")
    lamp_shader.inputs["Emission Strength"].default_value=1.1
    moss_tiles={}
    for base in roof+shingles+clay:
        m=base.copy(); m.name=base.name+" / damp edge"
        nodes,links=m.node_tree.nodes,m.node_tree.links
        shader=next(n for n in nodes if n.type=="BSDF_PRINCIPLED")
        original=shader.inputs["Base Color"].links[0].from_socket
        coord=nodes.new("ShaderNodeTexCoord")
        patch=nodes.new("ShaderNodeTexNoise")
        patch.inputs["Scale"].default_value=6
        patch.inputs["Detail"].default_value=5
        links.new(coord.outputs["Object"],patch.inputs["Vector"])
        mask=nodes.new("ShaderNodeValToRGB")
        mask.color_ramp.elements[0].position=.52
        mask.color_ramp.elements[1].position=.73
        links.new(patch.outputs["Fac"],mask.inputs["Fac"])
        mix=nodes.new("ShaderNodeMixRGB")
        links.new(mask.outputs["Color"],mix.inputs[0])
        links.new(original,mix.inputs[1])
        mix.inputs[2].default_value=linear("485c39")
        links.new(mix.outputs["Color"],shader.inputs["Base Color"])
        moss_tiles[base.name]=m
    needles=[mat("Needle foliage "+str(i),a,b,5,.92,bump=.035) for i,(a,b) in enumerate([
        ("253d2c","435b38"),("314632","536548"),("394c34","63724b"),("293e32","475b44")])]
    grass=[mat("Meadow blade "+str(i),h,rough=.95) for i,h in enumerate(("526239","687748","788354","435536"))]
    water=mat("River / silt and ripples","304d4c","58706a",2.2,.26,.24,.075,(.5,2.5,1))
    ochre=mat("Dry reed","8a7649","aa965f",6,.9,bump=.02)
    cloth=mat("Canvas awning","706548","a29166",9,.94,bump=.03)

    class Batch:
        def __init__(self):
            self.v=[]; self.f=[]; self.mi=[]; self.mats=[]; self.grain=[]
            self.origin=Vector((0,0,0)); self.rot=Matrix.Identity(3)
        def transform(self,p):
            return self.origin+self.rot@Vector(p)
        def poly(self,verts,faces,material,grain=None):
            start=len(self.v)
            self.v.extend(tuple(self.transform(v)) for v in verts)
            self.grain.extend(grain if grain is not None else [tuple(v) for v in verts])
            self.f.extend(tuple(start+i for i in f) for f in faces)
            if material not in self.mats: self.mats.append(material)
            self.mi.extend([self.mats.index(material)]*len(faces))
        def box(self,c,d,m,angles=(0,0,0)):
            r=Euler(angles).to_matrix()
            local=[Vector((x*d[0]/2,y*d[1]/2,z*d[2]/2))
                   for x,y,z in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                                 (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
            vs=[Vector(c)+r@v for v in local]
            axis=sorted(range(3),key=lambda i:d[i],reverse=True)
            offset=Vector(c)*.371
            grain=[tuple(Vector((v[axis[0]],v[axis[1]],v[axis[2]]))+offset) for v in local]
            self.poly(vs,[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m,grain)
        def beam(self,a,b,width,m):
            a,b=Vector(a),Vector(b)
            q=(b-a).to_track_quat("Z","Y")
            self.box((a+b)/2,(width,width,(b-a).length),m,q.to_euler())
        def tube(self,a,b,r1,r2,m,n=8):
            a,b=Vector(a),Vector(b)
            rot=(b-a).to_track_quat("Z","Y").to_matrix()
            vs=[]
            for pt,r in ((a,r1),(b,r2)):
                for i in range(n):
                    t=i*2*math.pi/n
                    vs.append(pt+rot@Vector((r*math.cos(t),r*math.sin(t),0)))
            fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]
            fs.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
            self.poly(vs,fs,m)
        def finish(self,name,col,bevel=0,smooth=False):
            if not self.v: return None
            me=bpy.data.meshes.new(name)
            me.from_pydata(self.v,[],self.f); me.update()
            if any(m in wood for m in self.mats):
                attr=me.attributes.new("grain_coord","FLOAT_VECTOR","POINT")
                attr.data.foreach_set("vector",[v for p in self.grain for v in p])
            obj=bpy.data.objects.new(name,me); collections[col].objects.link(obj)
            for m in self.mats: me.materials.append(m)
            for p,i in zip(me.polygons,self.mi):
                p.material_index=i; p.use_smooth=smooth
            if bevel:
                mod=obj.modifiers.new("Worn edge highlights","BEVEL")
                mod.width=bevel; mod.segments=2
                mod=obj.modifiers.new("Face normals","WEIGHTED_NORMAL")
            return obj

    def smooth(a,b,x):
        t=max(0,min(1,(x-a)/(b-a)))
        return t*t*(3-2*t)
    def river_x(y):
        return -9.6+1.8*math.sin(y*.22)+.45*math.sin(y*.49)
    def ground(x,y):
        n=noise.fractal(Vector((x*.085,y*.085,2.4)),1.0,2.0,4)
        outer=max(smooth(13,30,abs(x)),smooth(14,30,y),smooth(17,34,-y))
        base=.11*math.sin(x*.45)*math.cos(y*.37)+.13*n
        base+=outer*(2.1+2.5*n+1.1*math.sin(y*.22+x*.13))
        channel=1-smooth(1.55,2.7,abs(x-river_x(y)))
        return base*(1-channel)-.95*channel
    land=Batch()
    nx,ny=221,191
    vs=[(x,y,ground(x,y)) for j in range(ny) for i in range(nx)
        for x,y in [(-44+i*.4,-38+j*.4)]]
    fs=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i)
        for j in range(ny-1) for i in range(nx-1)]
    land.poly(vs,fs,turf)
    terrain=land.finish("Continuous valley terrain","Landscape",smooth=True)
    terrain.data.materials.append(gravel)
    for face in terrain.data.polygons:
        p=face.center
        distance=abs(p.x-river_x(p.y))
        if 1.85<distance<2.8+noise.noise(Vector((p.x*2,p.y*2,0)))*.25:
            face.material_index=1
    stream=Batch()
    vs=[]
    for j in range(191):
        y=-38+j*.4
        for k in range(9):
            x=river_x(y)+(k/8*2-1)*2.55
            z=-.30+.013*math.sin(y*4+x*1.3)+.008*math.sin(y*8-x*2)
            vs.append((x,y,z))
    stream.poly(vs,[(j*9+k,j*9+k+1,(j+1)*9+k+1,(j+1)*9+k)
                    for j in range(190) for k in range(8)],water)
    stream.finish("River surface","Water and bridge",smooth=True)

    # Main route and secondary lanes follow the terrain.
    routes=[
        [(-18,-6),(-13,-3),(-9,-2),(-5,-2),(0,-1),(4,-.3),(9,-2),(15,-4)],
        [(-3,-2),(-4.3,1),(-4.3,2.5),(0,6),(4,7),(10,10)],
        [(8,-2),(8,0),(9,2)],
    ]
    def catmull(points,steps=18):
        out=[]
        q=[points[0]]+points+[points[-1]]
        for k in range(1,len(q)-2):
            p0,p1,p2,p3=[Vector(p) for p in q[k-1:k+3]]
            for j in range(steps):
                t=j/steps
                p=.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)
                out.append(p)
        out.append(Vector(points[-1]))
        return out
    roadpoints=[]
    roads=Batch(); cobbles=Batch()
    for route in routes:
        path=catmull(route)
        roadpoints.extend(path)
        vs=[]
        for i,p in enumerate(path):
            tangent=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
            side=Vector((-tangent.y,tangent.x))
            for sign in (-1,1):
                q=p+side*sign*(.82+rng.uniform(-.08,.08))
                vs.append((q.x,q.y,ground(q.x,q.y)+.045))
            if i%2==0 and abs(p.x-river_x(p.y))>2.5:
                for k in (-1,0,1):
                    if rng.random()<.38: continue
                    q=p+side*(k*.43+rng.uniform(-.18,.18))+tangent*rng.uniform(-.12,.12)
                    cobbles.box((q.x,q.y,ground(q.x,q.y)+.072),
                        (rng.uniform(.23,.37),rng.uniform(.24,.39),.07),
                        rng.choice(stone), (0,0,rng.uniform(-.2,.2)))
        roads.poly(vs,[(i,i+1,i+3,i+2) for i in range(0,len(vs)-2,2)],gravel)
    roads.finish("Worn road surfaces","Landscape")
    cobbles.finish("Embedded road stones","Street details",.035)

    # Timber bridge crosses the river on piers.
    bridge=Batch()
    cy=-2
    for i in range(34):
        x=-13.1+i*.245
        bridge.box((x,cy,.38),(.232,2.15,.16),rng.choice(wood))
    for y in (cy-.83,cy+.83):
        bridge.box((-9.05,y,.18),(8.6,.2,.22),wood[0])
        for x in (-12.9,-10.9,-8.9,-6.9,-5.2):
            bridge.box((x,y,-.1),(.20,.20,2.15),wood[0])
            bridge.tube((x,y,.92),(x,y,.98),.065,.065,iron)
        bridge.box((-9.05,y,.99),(8.5,.12,.13),wood[1])
        for x in (-12.8,-10.8,-8.8,-6.8):
            bridge.beam((x,y,.45),(x+1.8,y,.95),.09,wood[0])
    bridge.finish("Pile bridge, rails and joinery","Water and bridge",.025)

    footprints=[]
    def building(name,x,y,w,d,h,angle,style=0):
        z=ground(x,y)+.07
        footprints.append((x,y,max(w,d)*.68+1))
        b=Batch()
        b.origin=Vector((x,y,z)); b.rot=Euler((0,0,angle)).to_matrix()
        floor=.48
        b.box((0,0,.20),(w+.28,d+.28,.40),stone[0])
        # Staggered foundation courses, including visible side and front faces.
        for row in range(2):
            count=max(3,round(w/.7))
            for i in range(count):
                xx=-w/2+(i+.5)*w/count
                b.box((xx,-d/2-.08,.12+row*.22),(w/count-.025,.22,.20),rng.choice(stone))
            count=max(3,round(d/.7))
            for i in range(count):
                yy=-d/2+(i+.5)*d/count
                b.box((w/2+.08,yy,.12+row*.22),(.22,d/count-.025,.20),rng.choice(stone))
        b.box((0,0,floor-.05),(w,d,.13),wood[0])
        # True facade openings. Doors and glazing sit behind the outer face.
        doorx=-w*.20
        openings=[(doorx-.48,doorx+.48,floor,floor+2.05)]
        windows=[w*.23] if w<5 else [-w*.39,w*.12,w*.38]
        for wx in windows:
            openings.append((wx-.43,wx+.43,floor+1.0,floor+2.12))
        if h>3.5:
            for wx in (-w*.30,0,w*.30):
                openings.append((wx-.42,wx+.42,floor+2.65,floor+3.55))
        def subtract(lo,hi,intervals):
            spans=[(lo,hi)]
            for a,c in intervals:
                spans=[(u,v) for l,r in spans for u,v in ((l,min(r,a)),(max(l,c),r)) if v-u>.015]
            return spans
        cuts=sorted(set([floor,floor+h]+[floor+i*.22 for i in range(1,math.ceil(h/.22)) if i*.22<h]
                        +[max(floor,min(floor+h,zv)) for op in openings for zv in op[2:]]))
        for za,zb in zip(cuts,cuts[1:]):
            mid=(za+zb)/2
            holes=[(a,c) for a,c,lo,hi in openings if lo<mid<hi]
            for left,right in subtract(-w/2,w/2,holes):
                if style==2:
                    count=max(1,round((right-left)/.65))
                    for k in range(count):
                        span=(right-left)/count
                        b.box((left+(k+.5)*span,-d/2,mid),(span-.012,.24,zb-za-.012),rng.choice(stone))
                else:
                    b.box(((left+right)/2,-d/2,mid),(right-left,.24,zb-za-.008),
                          plaster if style==1 else rng.choice(wood))
        b.box((0,d/2,floor+h/2),(w,.23,h),plaster if style==1 else wood[0])
        for sign in (-1,1):
            side_windows=(-d*.23,d*.23)
            yc=sorted(set([-d/2,d/2]+[v+off for v in side_windows for off in (-.39,.39)]))
            levels=[(floor+1.05,floor+2.10)]
            if h>3.5: levels.append((floor+2.72,floor+3.53))
            zcuts=sorted([floor,floor+h]+[zv for level in levels for zv in level])
            for ya,yb in zip(yc,yc[1:]):
                mid=(ya+yb)/2
                in_window=any(abs(mid-v)<.39 for v in side_windows)
                for za,zb in zip(zcuts,zcuts[1:]):
                    if in_window and any(lo<(za+zb)/2<hi for lo,hi in levels): continue
                    b.box((sign*w/2,mid,(za+zb)/2),(.22,yb-ya,zb-za),
                          plaster if style==1 else stone[1] if style==2 else wood[1])
            for zlo,zhi in levels:
                for yy in side_windows:
                    xx=sign*(w/2-.10)
                    b.box((xx,yy,(zlo+zhi)/2),(.06,.77,zhi-zlo),glass)
                    for yj in (yy-.40,yy,yy+.40):
                        b.box((sign*(w/2+.015),yj,(zlo+zhi)/2),(.23,.065,zhi-zlo+.09),wood[0])
                    for zj in (zlo,zhi,(zlo+zhi)/2):
                        b.box((sign*(w/2+.015),yy,zj),(.23,.86,.065),wood[0])
                    b.box((sign*(w/2+.15),yy,zlo-.045),(.42,.99,.10),wood[1])
            if h>3.5:
                b.box((sign*(w/2+.12),0,floor+2.43),(.14,d+.14,.16),wood[0])
            for yy in (-d/2,d/2):
                b.box((sign*w/2,yy,floor+h/2),(.19,.19,h+.12),wood[0])
        front=-d/2
        # Recessed door leaf, jambs, threshold, iron fittings.
        b.box((doorx,front+.32,floor+1.02),(.93,.10,2.02),dark)
        for i in range(6):
            b.box((doorx-.39+i*.156,front+.22,floor+1.02),(.15,.06,1.98),wood[1+i%2])
        for xx in (doorx-.52,doorx+.52):
            b.box((xx,front+.11,floor+1.04),(.10,.48,2.12),wood[0])
        b.box((doorx,front+.11,floor+2.10),(1.14,.48,.13),wood[0])
        b.box((doorx,front-.08,floor),(1.15,.5,.10),stone[2])
        for zz in (floor+.35,floor+1.65):
            b.box((doorx,front+.20,zz),(.81,.035,.065),iron)
        b.tube((doorx+.30,front+.18,floor+1.0),(doorx+.30,front+.08,floor+1.0),.045,.045,iron)
        for a,c,lo,hi in openings[1:]:
            wx=(a+c)/2; zz=(lo+hi)/2
            b.box((wx,front+.13,zz),(c-a,.06,hi-lo),glass)
            for xx in (a,c):
                b.box((xx,front-.01,zz),(.075,.28,hi-lo+.1),wood[0])
            for zbar in (lo,hi,zz):
                b.box((wx,front-.015,zbar),(c-a+.09,.25,.065),wood[0])
            b.box((wx,front-.02,zz),(.05,.24,hi-lo),wood[0])
            b.box((wx,front-.19,lo-.04),(c-a+.23,.46,.10),wood[1])
        for xx in (-w/2,w/2):
            b.box((xx,front-.06,floor+h/2),(.18,.22,h+.12),wood[0])
        b.box((0,front-.06,floor+h-.03),(w+.26,.24,.19),wood[0])
        for step in range(3):
            b.box((doorx,front-.30-step*.30,.36-step*.12),(1.37,.42,.18),stone[step%4])
        if style==1:
            # A small supported entry canopy gives the inn a distinct silhouette.
            b.box((doorx,front-.47,floor+2.42),(1.75,1.06,.12),roof[1],(.11,0,0))
            for xx in (doorx-.73,doorx+.73):
                b.beam((xx,front-.82,.20),(xx,front-.82,floor+2.36),.12,wood[0])
                b.beam((xx,front-.82,floor+1.97),(xx,front-.32,floor+2.36),.075,wood[0])
        tiles=shingles if style==0 else clay if style==2 else roof
        eave=floor+h+.08; rise=d*(.31 if style==2 else .42 if style==0 else .37); half=d/2+.38
        b.poly([(-w/2-.4,-half,eave),(w/2+.4,-half,eave),
                (-w/2-.4,0,eave+rise),(w/2+.4,0,eave+rise),
                (-w/2-.4,half,eave),(w/2+.4,half,eave)],
               [(0,1,3,2),(2,3,5,4)],tiles[0])
        edge_top=eave+rise*(1-(d/2)/half)-.035
        for xx in (-w/2,w/2):
            b.poly([(xx,-d/2,eave-.06),(xx,d/2,eave-.06),
                    (xx,d/2,edge_top),(xx,0,eave+rise-.035),(xx,-d/2,edge_top)],
                   [(0,1,2,3,4)] if xx>0 else [(4,3,2,1,0)],plaster if style==1 else wood[1])
        slope=math.atan2(rise,half)
        rows=max(4,round(half/.34)); cols=max(5,round((w+.8)/.45))
        tw=(w+.8)/cols
        for side in (-1,1):
            for row in range(rows):
                t=(row+.5)/rows
                yy=side*half*(1-t); zz=eave+rise*t+.045
                for k in range(cols+1):
                    left=max(-w/2-.4,-w/2-.4+(k-(row%2)*.5)*tw)
                    right=min(w/2+.4,-w/2-.4+(k+1-(row%2)*.5)*tw)
                    if right-left<.04: continue
                    tile=rng.choice(tiles)
                    if side==-1 and row<2 and abs((left+right)/2+w*.32)<w*.14 and rng.random()<.8:
                        tile=moss_tiles[tile.name]
                    b.box(((left+right)/2,yy,zz+rng.uniform(-.008,.008)),
                          (right-left-.012,half/rows/math.cos(slope)*1.08,.06),
                          tile,(-side*slope,0,0))
            b.box((0,side*half,eave-.04),(w+.92,.14,.19),wood[0])
        # Eave gutters, elbows and downpipes.
        for side in (-1,1):
            yy=side*(half+.045)
            b.tube((-w/2-.38,yy,eave-.10),(w/2+.38,yy,eave-.10),.065,.065,iron,10)
            xx=w/2+.14
            b.tube((xx,yy,eave-.10),(xx,side*(d/2+.16),eave-.40),.045,.045,iron)
            b.tube((xx,side*(d/2+.16),eave-.40),(xx,side*(d/2+.16),.12),.045,.045,iron)
        b.box((0,0,eave+rise+.10),(w+.98,.21,.16),tiles[1])
        for xx in (-w/2-.34,w/2+.34):
            b.beam((xx,-half,eave-.05),(xx,0,eave+rise),.16,wood[0])
            b.beam((xx,0,eave+rise),(xx,half,eave-.05),.16,wood[0])
        for xx in [(-w/2)+i*.7 for i in range(int(w/.7)+1)]:
            b.beam((xx,front+.15,eave-.25),(xx,-half,eave-.08),.115,wood[0])
        if style==1 and h>3.5:
            # Small wall-mounted entry lantern, set beside the recessed leaf.
            lx=doorx+.72
            b.beam((lx,front-.10,floor+1.92),(lx,front-.38,floor+1.92),.045,iron)
            b.box((lx,front-.38,floor+1.77),(.15,.15,.23),lampglass)
            for dz in (1.64,1.90):
                b.box((lx,front-.38,floor+dz),(.21,.21,.045),iron)
            for cx in (-w*.27,w*.27):
                fy=-half*.72
                bz=eave+rise*.28
                b.box((cx,fy+.47,bz+.35),(1.02,.85,.70),wood[0])
                b.box((cx,fy+.015,bz+.36),(.69,.08,.50),dark)
                b.box((cx,fy-.035,bz+.36),(.53,.035,.40),glass)
                for dx in (-.36,0,.36):
                    b.box((cx+dx,fy-.07,bz+.36),(.055,.11,.58),wood[1])
                for dz in (.08,.64):
                    b.box((cx,fy-.07,bz+dz),(.78,.11,.06),wood[1])
                b.poly([(cx-.55,fy-.03,bz+.70),(cx+.55,fy-.03,bz+.70),(cx,fy-.03,bz+1.14)],
                       [(0,1,2)],wood[0])
                a=math.atan2(.44,.65)
                for s in (-1,1):
                    b.box((cx+s*.325,fy+.45,bz+.94),(.79,1.20,.09),tiles[1],(0,s*a,0))
                b.box((cx,fy+.45,bz+1.19),(.12,1.23,.10),tiles[0])
        # Gable framing and exposed braces.
        for xx in (-w/2-.13,w/2+.13):
            b.beam((xx,-d/2,eave),(xx,0,eave+rise*.90),.13,wood[0])
            b.beam((xx,0,eave+rise*.90),(xx,d/2,eave),.13,wood[0])
            b.beam((xx,0,eave),(xx,0,eave+rise*.90),.12,wood[0])
            b.beam((xx,-d*.31,eave+.03),(xx,0,eave+rise*.67),.10,wood[0])
            b.beam((xx,d*.31,eave+.03),(xx,0,eave+rise*.67),.10,wood[0])
        # Only the homes and inn have masonry chimneys.
        if style!=2:
            cx=w*.30; cz=eave+rise*.8
            b.box((cx,.18,cz+.36),(.53,.58,1.25),stone[0])
            for k in range(5):
                b.box((cx,.18,cz-.10+k*.23),(.57,.62,.205),stone[k%4])
            b.box((cx,.18,cz+1.03),(.70,.74,.13),stone[2])
        else:
            # Open-sided workshop lean-to for stacked materials.
            b.box((w/2+.62,0,2.15),(1.45,d*.85,.10),tiles[1],(0,.22,0))
            for yy in (-d*.37,d*.37):
                b.beam((w/2+1.20,yy,0),(w/2+1.20,yy,2.0),.14,wood[0])
        b.finish(name,"Village",.022)
        return z

    for params in [
        ("Riverside inn",2.4,5.2,6.0,4.0,3.9,0,1),
        ("Mill house",-3.6,4.1,3.5,3.4,2.9,-.12,0),
        ("Stone workshop",9.3,2.0,4.7,3.6,3.1,.18,2),
        ("North cottage",10.0,10.0,3.7,3.0,2.8,-.22,0),
        ("Bank cottage",-3.3,9.0,3.5,3.0,2.7,.08,1),
    ]:
        building(*params)

    # Market furniture and weathered storage.
    props=Batch()
    def barrel(x,y,z):
        for k in range(12):
            a=k*2*math.pi/12; c=(k+1)*2*math.pi/12
            vs=[]
            for zz,rr in ((0,.25),(.18,.29),(.53,.29),(.73,.25)):
                for t in (a,c):
                    vs.append((x+rr*math.cos(t),y+rr*math.sin(t),z+zz))
            props.poly(vs,[(0,1,3,2),(2,3,5,4),(4,5,7,6)],wood[k%3])
        props.tube((x,y,z+.70),(x,y,z+.73),.25,.25,wood[1],12)
        for zz,rr in ((.12,.28),(.57,.28)):
            for k in range(12):
                a=k*2*math.pi/12; c=(k+1)*2*math.pi/12
                vs=[(x+rr*math.cos(t),y+rr*math.sin(t),z+v)
                    for v in (zz,zz+.055) for t in (a,c)]
                props.poly(vs,[(0,1,3,2)],iron)
    def crate(x,y,z,s):
        props.box((x,y,z+s/2),(s,s,s),wood[0])
        for k in range(4):
            xx=x-s/2+(k+.5)*s/4
            props.box((xx,y-s/2-.015,z+s/2),(s/4-.015,.045,s-.045),wood[k%3])
        for zz in (z+.07,z+s-.07):
            props.box((x,y-s/2-.05,zz),(s+.04,.065,.09),wood[1])
        props.beam((x-s*.40,y-s/2-.08,z+.12),(x+s*.40,y-s/2-.08,z+s-.12),.085,wood[1])
    for x,y in ((-.9,3.0),(-1.6,3.0),(6.1,3.0),(6.7,3.0),(-5.5,2.1),(11.9,1.3)):
        barrel(x,y,ground(x,y)+.04)
    for x,y in ((-1.1,2.1),(-1.9,2.2),(6.2,2.15),(11.7,.45)):
        crate(x,y,ground(x,y)+.03,.63)
    # Two canvas stalls in the village square.
    for stall,(x,y,turn) in enumerate(((1.1,-4.3,.05),(4.5,-4.1,-.10))):
        props.origin=Vector((x,y,ground(x,y)))
        props.rot=Euler((0,0,turn)).to_matrix()
        for xx in (-1.15,1.15):
            for yy in (-.7,.7):
                props.beam((xx,yy,0),(xx,yy,2.15+(yy+.7)*.12),.095,wood[0])
        props.box((0,0,.88),(2.45,1.48,.13),wood[1])
        for xx in (-1.1,1.1):
            props.beam((xx,-.6,.10),(xx,.6,.8),.075,wood[0])
        tarp=[]
        for j in range(5):
            yy=-.95+j*.475
            for i in range(9):
                xx=-1.35+i*2.7/8
                sag=.25*math.sin(math.pi*i/8)*math.sin(math.pi*j/4)
                tarp.append((xx,yy,2.27+yy*.12-sag+.018*math.sin(i*2.8)))
        props.poly(tarp,[(j*9+i,j*9+i+1,(j+1)*9+i+1,(j+1)*9+i)
                         for j in range(4) for i in range(8)],cloth)
        for i in range(8):
            a=tarp[i]; c=tarp[i+1]
            props.poly([a,c,(c[0],c[1]-.025,c[2]-.14),(a[0],a[1]-.025,a[2]-.14)],
                       [(0,1,2,3)],cloth)
        for xx in (-1.15,1.15):
            props.beam((xx,-.7,2.16),(xx,.7,2.32),.055,wood[0])
        if stall==0:
            for k in range(3):
                props.box((-.78+k*.76,-.02,1.06),(.64,.93,.27),wood[k%3])
                for m in range(5):
                    xx=-1.0+k*.76+(m%2)*.28
                    yy=-.32+(m//2)*.29
                    props.tube((xx,yy,1.16),(xx,yy,1.32),.11,.065,ochre,7)
        else:
            for k in range(4):
                xx=-.86+k*.55
                props.tube((xx,0,.95),(xx,0,1.39),.18,.12,wood[1],10)
                props.tube((xx,0,1.37),(xx,0,1.42),.13,.13,iron,10)
            props.box((.65,.42,1.04),(.55,.27,.18),cloth)
    props.origin=Vector((0,0,0)); props.rot=Matrix.Identity(3)
    # Fences along the edge of the cottage plots.
    for a,b in [((-6,7),(-6,11)),((-6,11),(-1,11)),((5.5,11.5),(11,11.5)),
                ((12,7),(12,10.5))]:
        a,b=Vector(a),Vector(b)
        n=max(2,round((b-a).length/1.15))
        posts=[]
        for i in range(n+1):
            p=a+(b-a)*i/n; z=ground(p.x,p.y)
            props.beam((p.x,p.y,z-.12),(p.x,p.y,z+1.0),.13,wood[0])
            posts.append((p.x,p.y,z))
        for p,q in zip(posts,posts[1:]):
            for h in (.4,.78):
                props.beam((p[0],p[1],p[2]+h),(q[0],q[1],q[2]+h),.095,wood[1])
    props.finish("Market, storage and plot fences","Street details",.018)

    # Ground cover uses clustered growth and varied branching.
    plants=Batch(); rocks=Batch()
    def rock(x,y,z,sx,sy,sz,m):
        n=7; vs=[]
        for h,r in ((-.7,.65),(-.1,1),(.55,.76),(.85,.30)):
            for k in range(n):
                a=k*2*math.pi/n
                rr=r*rng.uniform(.80,1.13)
                vs.append((x+sx*rr*math.cos(a),y+sy*rr*math.sin(a),z+sz*h))
        fs=[tuple(reversed(range(n))),tuple(range(3*n,4*n))]
        for j in range(3):
            fs.extend((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for k in range(n))
        rocks.poly(vs,fs,m)
    for y in [i*.48-18 for i in range(83)]:
        for side in (-1,1):
            x=river_x(y)+side*rng.uniform(2.0,3.2)
            size=rng.uniform(.08,.32)
            rock(x,y,ground(x,y)+.04,size*1.3,size,size*.8,rng.choice(stone))
    for i in range(110):
        x,y=rng.uniform(-22,22),rng.uniform(-19,21)
        if any((x-a)**2+(y-b)**2<r*r for a,b,r in footprints): continue
        if min((p.x-x)**2+(p.y-y)**2 for p in roadpoints)<1.4: continue
        if abs(x-river_x(y))<2.6: continue
        size=rng.uniform(.14,.48)
        rock(x,y,ground(x,y),size*1.3,size,size*.9,rng.choice(stone+[moss]))
    rocks.finish("River gravel and scattered outcrops","Landscape",.015)

    def fir(x,y,h):
        z=ground(x,y)
        plants.tube((x,y,z-.12),(x,y,z+h*.96),h*.045,h*.012,wood[0],7)
        for tier in range(6):
            t=tier/6
            zz=z+h*(.22+.115*tier)
            radius=h*(.28-.20*t)*rng.uniform(.9,1.12)
            count=rng.randint(6,9)
            phase=rng.uniform(0,6.28)
            for k in range(count):
                a=phase+2*math.pi*k/count+rng.uniform(-.12,.12)
                length=radius*rng.uniform(.72,1.15)
                direction=Vector((math.cos(a),math.sin(a),0))
                across=Vector((-math.sin(a),math.cos(a),0))
                start=Vector((x,y,zz+rng.uniform(-.06,.06)))
                mid=start+direction*length*.54
                tip=start+direction*length+Vector((0,0,-h*.035))
                vs=[start+Vector((0,0,h*.07)),
                    mid+across*length*.32,
                    mid+Vector((0,0,h*.085)),
                    mid-across*length*.32,
                    mid-Vector((0,0,h*.025)),tip]
                plants.poly(vs,[(0,1,2),(0,2,3),(0,4,1),(0,3,4),
                                (1,5,2),(2,5,3),(1,4,5),(4,3,5)],rng.choice(needles))
        plants.tube((x,y,z+h*.83),(x,y,z+h*1.05),h*.075,.006,needles[1],7)
    def broadleaf(x,y,h):
        z=ground(x,y)
        plants.tube((x,y,z-.12),(x,y,z+h*.67),h*.045,h*.018,wood[0],8)
        for j in range(8):
            a=2*math.pi*j/8+rng.uniform(-.25,.25)
            r=h*rng.uniform(.13,.25)
            cx=x+r*math.cos(a); cy=y+r*math.sin(a); cz=z+h*rng.uniform(.64,.86)
            plants.tube((x,y,z+h*.42),(cx,cy,cz),h*.018,h*.006,wood[0],6)
            n=9; vs=[]
            for hh,rr in ((-.6,.52),(-.08,1),(.55,.72),(.85,.22)):
                for k in range(n):
                    t=k*2*math.pi/n
                    rad=h*.18*rr*rng.uniform(.75,1.22)
                    vs.append((cx+rad*math.cos(t),cy+rad*math.sin(t),cz+h*.19*hh))
            fs=[]
            for ring in range(3):
                for k in range(n):
                    q=ring*n+k; v=ring*n+(k+1)%n
                    fs.extend(((q,v,v+n),(q,v+n,q+n)))
            fs.append(tuple(range(3*n,4*n)))
            plants.poly(vs,fs,rng.choice([needles[1],needles[2],moss]))
    for i in range(190):
        x,y=rng.uniform(-30,30),rng.uniform(-24,29)
        if -13<x<15 and -10<y<13: continue
        if abs(x-river_x(y))<3.3: continue
        if min((p.x-x)**2+(p.y-y)**2 for p in roadpoints)<5: continue
        (broadleaf if rng.random()<.32 else fir)(x,y,rng.uniform(3.2,7.0))
    for x,y,h in ((-6.5,7,4.3),(-6.7,10,4.7),(12.8,8,5.2),(12.8,11,4.1),
                  (5.5,12.3,4.4),(-1,12.8,4.6),(-15,1,5.5),(-16,5,4.8)):
        (broadleaf if x<0 and y>6 else fir)(x,y,h)
    # Reed beds occupy patches on the banks, with exposed gaps between them.
    for i in range(58):
        y=rng.uniform(-17,19); side=rng.choice((-1,1))
        if abs(y+2)<1.6: continue
        x=river_x(y)+side*rng.uniform(2.0,2.75)
        for k in range(rng.randint(4,8)):
            px=x+rng.uniform(-.15,.15); py=y+rng.uniform(-.20,.20)
            z=ground(px,py)-.05; h=rng.uniform(.35,.85)
            plants.tube((px,py,z),(px+.06,py,z+h),.012,.007,ochre,5)
            if k%3==0:
                plants.tube((px+.06,py,z+h-.10),(px+.06,py,z+h+.05),.032,.025,wood[0],6)
    # Low, connected growth softens the transition from paths to woodland.
    for cx,cy in [(-6.2,5),(-5.8,9),(-1,10.8),(5.8,10.8),(12,5.8),
                  (12.7,-.2),(-5,-4.8),(5.8,-6.0),(-13,-5.5)]:
        for clump in range(12):
            x=cx+rng.uniform(-1.0,1.0); y=cy+rng.uniform(-.8,.8)
            if min((p.x-x)**2+(p.y-y)**2 for p in roadpoints)<.9: continue
            if abs(x-river_x(y))<2.2: continue
            z=ground(x,y)-.025
            for sprig in range(7):
                a=2*math.pi*sprig/7+rng.uniform(-.2,.2)
                h=rng.uniform(.20,.54)
                direction=Vector((math.cos(a),math.sin(a),0))
                across=Vector((-math.sin(a),math.cos(a),0))
                root=Vector((x,y,z))
                tip=root+direction*h*.55+Vector((0,0,h))
                mid=(root+tip)/2
                plants.poly([root,mid+across*h*.16,tip,mid-across*h*.16,
                             mid+Vector((0,0,h*.09))],
                            [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],rng.choice(needles+[moss]))
    plants.finish("Branching conifers and trunks","Vegetation")
    ripples=Batch()
    ripplemat=mat("River glints","58716b","70877e",8,.32,.18,.015)
    for x in (-12.5,-10.9,-8.9,-6.9):
        for j in range(3):
            radius=.24+j*.19
            start=rng.uniform(-.3,.3)
            vs=[]
            for k in range(13):
                a=start+math.pi*.8*k/12
                for r in (radius,radius+.018):
                    vs.append((x+r*math.cos(a),-2+.83+r*1.7*math.sin(a),-.271))
            ripples.poly(vs,[(k,k+1,k+3,k+2) for k in range(0,24,2)],ripplemat)
    ripples.finish("Small wakes at bridge piles","Water and bridge")
    meadow=Batch()
    for i in range(18000):
        x,y=rng.uniform(-19,18),rng.uniform(-15,17)
        if abs(x-river_x(y))<2.65: continue
        if any((x-a)**2+(y-b)**2<r*r*.78 for a,b,r in footprints): continue
        if min((p.x-x)**2+(p.y-y)**2 for p in roadpoints)<.9: continue
        if abs(x-2.8)<3.3 and abs(y+4.2)<1.2: continue
        patch=noise.noise(Vector((x*.45,y*.45,1)))
        if rng.random()>.55+patch*.45: continue
        z=ground(x,y)-.025
        for k in range(rng.randint(3,5)):
            a=rng.uniform(0,6.28)
            dx,dy=math.cos(a),math.sin(a)
            h=rng.uniform(.10,.30)*(1+patch*.35)
            meadow.poly([(x-dy*.019,y+dx*.019,z),(x+dy*.019,y-dx*.019,z),
                         (x+dx*h*.35,y+dy*h*.35,z+h)],[(0,1,2)],rng.choice(grass))
    meadow.finish("Meadow tussocks","Vegetation")

    def aim(obj,pt):
        obj.rotation_euler=(Vector(pt)-obj.location).to_track_quat("-Z","Y").to_euler()
    col=collections["Cameras and light"]
    sun=bpy.data.lights.new("Late afternoon sun","SUN")
    sun.energy=3.3; sun.angle=.035
    sun.color=linear("ffe2b9")[:3]
    ob=bpy.data.objects.new("Late afternoon sun",sun); col.objects.link(ob)
    ob.location=(-14,-12,23); aim(ob,(0,0,0))
    fill=bpy.data.lights.new("Open sky fill","AREA")
    fill.energy=8000; fill.shape="DISK"; fill.size=20
    fill.color=linear("c9ddff")[:3]
    ob=bpy.data.objects.new("Open sky fill",fill); col.objects.link(ob)
    ob.location=(5,-3,22); aim(ob,(0,0,0))
    world=bpy.data.worlds.new("Valley daylight")
    scene.world=world; world.use_nodes=True
    bg=next(n for n in world.node_tree.nodes if n.type=="BACKGROUND")
    bg.inputs["Color"].default_value=linear("a9c1d1")
    bg.inputs["Strength"].default_value=.35
    bounce=bpy.data.lights.new("Warm reflected entry light","AREA")
    bounce.energy=110; bounce.shape="DISK"; bounce.size=2.8
    bounce.color=linear("ffddb0")[:3]
    ob=bpy.data.objects.new("Warm reflected entry light",bounce); col.objects.link(ob)
    ob.location=(1.0,.8,3.0); aim(ob,(1.2,3.2,1.5))
    camdata=bpy.data.cameras.new("Map camera")
    cam=bpy.data.objects.new("Map camera",camdata); col.objects.link(cam)
    cam.location=(23,-34,26); aim(cam,(-.8,1,1.0))
    camdata.type="ORTHO"; camdata.ortho_scale=38
    scene.camera=cam
    scene.render.resolution_x=1600; scene.render.resolution_y=1050
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.view_settings.view_transform="AgX"
    try:
        scene.view_settings.look="AgX - Medium High Contrast"
    except TypeError:
        pass
    return scene


if __name__ == "__main__":
    import argparse
    import sys
    from pathlib import Path
    if not bpy.app.background:
        raise RuntimeError("Run the command-line entrypoint in background Blender only")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True)
    parser.add_argument("--render")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    output=Path(args.output).resolve()
    render=Path(args.render).resolve() if args.render else None
    for path in (output,render):
        if path and (path.exists() or not path.parent.is_dir()):
            raise ValueError("Choose a new file in an existing directory: "+str(path))
    if output.suffix.lower()!=".blend" or (render and render.suffix.lower()!=".png"):
        raise ValueError("Expected .blend and optional .png")
    scene=bpy.data.scenes.new("Greywater Crossing")
    bpy.context.window.scene=scene
    build(scene)
    bpy.data.libraries.write(str(output),{scene},fake_user=True,compress=True)
    if render:
        scene.render.filepath=str(render)
        bpy.ops.render.render(scene=scene.name,write_still=True)
