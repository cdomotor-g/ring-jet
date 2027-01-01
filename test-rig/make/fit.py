"""Check the test pieces: watertight, no clashes when put together, walls, overhangs. Also writes the trimmed impeller, the vanes and the motor cage.
usage: fit.py ASM_FOLDER   (the working positions saved by: pieces.py ASM_FOLDER). Saves ASM_FOLDER/asm.pkl for pictures.py"""
import trimesh,numpy as np,sys,os,itertools
R=os.path.dirname(os.path.abspath(__file__))+"/../../";P=R+'print-files/stl/'
def circ(p):
    A=np.c_[2*p,np.ones(len(p))];s=np.linalg.lstsq(A,(p**2).sum(1),rcond=None)[0];return s[:2],np.sqrt(s[2]+s[0]**2+s[1]**2)
def up(m,x0):   # print pose (z along x) -> motor coords
    m=m.copy();v=m.vertices;m.vertices=np.c_[v[:,2]+x0,v[:,0],v[:,1]];
    if m.volume<0:m.invert()
    return m
imp=trimesh.load(P+'impeller_x6.stl');v=imp.section([0,0,1],[0,0,1.]).vertices[:,:2];r=np.hypot(*(v-v.mean(0)).T);c,rr=circ(v[r>9]);print('impeller hub centre',c,rr);imp.apply_translation([-c[0],-c[1],0]);print('impeller tip radius',np.hypot(imp.vertices[:,0],imp.vertices[:,1]).max().round(3))
st=trimesh.load(P+'stator_x6.stl');print('stator outer radius',np.hypot(st.vertices[:,0],st.vertices[:,1]).max().round(3))
cg=trimesh.load(P+'motor_cage_x6.stl');s=cg.vertices[cg.vertices[:,2]>44.9];k=s[np.argmax(np.hypot(s[:,0],s[:,1]))];
f=s[:,:2];cv=np.cov((np.sign(f@k[:2])[:,None]*f).T);d=f[f@k[:2]>0].mean(0);a=np.arctan2(d[1],d[0]);print('cage legs at deg',np.degrees(a),'x-centre',np.hypot(*d));cg.apply_transform(trimesh.transformations.rotation_matrix(-a,[0,0,1]))
W=sys.argv[1]+'/';L=lambda n:trimesh.load(W+n+'.stl')
cc=trimesh.creation.cylinder(radius=16.6,height=80,sections=256);tr=trimesh.boolean.intersection([imp,cc],engine='manifold')
M=dict(body=L('test_pump_body'),fish=L('test_outlet_fishtail'),plain=L('test_outlet_plain'),old=L('test_outlet_old'),socket=L('test_pole_socket'),impeller=up(tr,96.5),vanes=up(st,124.),cage=up(cg,55.))
cyl=lambda x0,x1,r,y=0,z=0:trimesh.creation.cylinder(radius=r,segment=[[x0,y,z],[x1,y,z]],sections=96)
M['motor']=trimesh.util.concatenate([cyl(65,95,14),cyl(59,64,12)]);M['motor']=cyl(65,95,14);M['shaft']=cyl(95,107.5,1.5)
M['pole']=trimesh.creation.annulus(19.2,21.5,90,transform=trimesh.transformations.translation_matrix([115,0,35+45]))
for i,(y,z) in enumerate(itertools.product((-38,38),(-17,17))):M[f'screw{i}']=trimesh.util.concatenate([cyl(118,143,1.5,y,z)])
for n,m in M.items():
    if n in('body','fish','plain','old','socket'):print(f'{n:7s} watertight {m.is_watertight} bodies {m.body_count} volume {m.volume/1e3:.1f} cm3 min z/x {m.bounds.round(1).tolist()}')
names=list(M);pairs=[(a,b) for a,b in itertools.combinations(names,2) if not({a,b}<={'fish','plain','old'}) and not(a=='motor' and b=='shaft')]
bad=0
for a,b in pairs:
    if (M[a].bounds[0]>M[b].bounds[1]).any() or (M[b].bounds[0]>M[a].bounds[1]).any():continue
    v=trimesh.boolean.intersection([M[a],M[b]],engine='manifold').volume
    if v>.5:print('OVERLAP',a,b,round(v,2),'mm3');bad+=1
print('pairs checked',len(pairs),'overlaps',bad)
print('blade tip to bore gap',round(17-np.hypot(tr.vertices[:,0],tr.vertices[:,1]).max(),2),'vane ring to seat gap',round(17.975-np.hypot(st.vertices[:,0],st.vertices[:,1]).max(),2))
# thinnest walls: shoot rays inward from the skin
for n in('body','fish','plain','old','socket'):
    m=M[n];p,f=trimesh.sample.sample_surface(m,6000,seed=1);N=m.face_normals[f];hit,ri,_=m.ray.intersects_location(p-N*1e-3,-N,multiple_hits=False);t=np.linalg.norm(hit-p[ri],axis=1);print(n,'wall thickness: thinnest 1%',np.percentile(t,1).round(2),'mm, thinnest',t.min().round(2))
# printed files: overhang steeper than 50 deg from upright and not on the bed
for n in('test_pump_body','test_outlet_fishtail','test_outlet_plain','test_outlet_old','test_pole_socket'):
    m=trimesh.load(R+'test-rig/'+n+'.stl');c=m.triangles_center[:,2];nz=m.face_normals[:,2];k=(nz<-np.sin(np.radians(50)))&(c>.05);A=m.area_faces
    h=np.histogram(c[k],bins=np.arange(0,115,3),weights=A[k])[0];print(n,'watertight',m.is_watertight,'on bed cm2',round(A[(nz<-.99)&(c<.05)].sum()/100,1),'overhang cm2',round(A[k].sum()/100,2),{int(3*i):round(q) for i,q in enumerate(h) if q>3})

b=tr.copy();c=trimesh.load(P+'impeller_x6.stl');b.export(R+'test-rig/test_impeller.stl')
m=trimesh.load(R+'test-rig/test_impeller.stl');print('test_impeller watertight',m.is_watertight,m.body_count,m.extents.round(2))
import shutil
shutil.copy(P+'stator_x6.stl',R+'test-rig/test_vanes.stl');shutil.copy(P+'motor_cage_x6.stl',R+'test-rig/test_motor_cage.stl')
import pickle;pickle.dump({k:(v.vertices,v.faces) for k,v in M.items()},open(W+'asm.pkl','wb'))
