import numpy as np, xml.etree.ElementTree as ET,json,math
from pxr import Gf,UsdPhysics as P,UsdGeom as G,Sdf
from pathlib import Path
C='/World/AGV_configured_v66/TZAGV_B02_vendor_v4/TZAGV_B02_root/'
BASE=C+'base_link'
def vec(a):return Gf.Vec3f(*map(float,a))
def quat(R):return Gf.Quatf(Gf.Matrix3d(*R.T.flatten().tolist()).ExtractRotation().GetQuat())
def rot(axis,a):
 x,y,z=axis;K=np.array([[0,-z,y],[z,0,-x],[-y,x,0.]])
 return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*(K@K)
def xyz(e,k):return np.fromstring(e.get(k,'0 0 0'),sep=' ')
def tf(t,R=np.eye(3)):
 A=np.eye(4);A[:3,:3]=R;A[:3,3]=t;return A
def origin(e):
 x,y,z=xyz(e,'rpy');X,Y,Z=np.eye(3)
 return tf(xyz(e,'xyz'),rot(Z,z)@rot(Y,y)@rot(X,x))
def mass(p,m,c,I):
 val,U=np.linalg.eigh(I)
 if np.linalg.det(U)<0:U[:,0]*=-1
 if min(val)<=0 or m<=0:raise ValueError('Mass/inertia')
 a=P.MassAPI.Apply(p);a.CreateMassAttr().Set(float(m));a.CreateCenterOfMassAttr().Set(vec(c));a.CreateDiagonalInertiaAttr().Set(vec(val));a.CreatePrincipalAxesAttr().Set(quat(U))
def combine(items):
 m=sum(x[0] for x in items);c=sum(k*v for k,v,I in items)/m
 return m,c,sum(I+k*(np.eye(3)*np.dot(v-c,v-c)-np.outer(v-c,v-c)) for k,v,I in items)
def box(m,c,size):
 v=np.square(size);return m,np.array(c),np.diag(m*(v.sum()-v)/12)
def apply(st,folder,cfg,build=False):
 opts=json.loads((folder/'lift.json').read_text(encoding='utf-8-sig'))
 for k in ['travel_m','slide_kg','rail_kg','lift_N','lift_K','lift_D','lift_m_s','drop_m']:
  if k in cfg:opts[k]=cfg[k]
 if not np.isfinite([opts[k] for k in opts if isinstance(opts[k],(float,int))]).all() or min(opts[k] for k in ['travel_m','slide_kg','rail_kg','lift_N','lift_K','lift_D','lift_m_s'])<=0:raise ValueError('Lift settings')
 if not 0<=opts['drop_m']<=opts['travel_m'] or opts['drop_m']>.095:raise ValueError('Check CAD clearance: maximum test drop 95 mm')
 cfg['physics_D4']=opts
 mass(st.GetPrimAtPath(BASE),*combine([(90,np.array([0,0,.18]),np.diag([2.6090403,5.0177,5.6553802])),box(opts['rail_kg'],opts['rail_com'],opts['rail_size']),box(opts['electronics_kg'],opts['electronics_com'],opts['electronics_size'])]))
 u=ET.parse(folder/'Design3_arms_candidate.urdf')
 T={'base_link':np.eye(4)}
 def add(n,parent,A,kind,axis,lo,hi,eff,speed,pos,K,D,jname):
  p=st.DefinePrim(C+n,'Xform');P.RigidBodyAPI.Apply(p)
  rev=kind=='revolute';fixed=kind=='fixed'
  j=(P.FixedJoint if fixed else P.RevoluteJoint if rev else P.PrismaticJoint).Define(st,C+n+'/'+jname)
  j.CreateBody0Rel().SetTargets([C+parent]);j.CreateBody1Rel().SetTargets([C+n])
  j.CreateLocalPos0Attr().Set(vec(A[:3,3]));j.CreateLocalRot0Attr().Set(quat(A[:3,:3]))
  j.CreateLocalPos1Attr().Set(vec([0]*3));j.CreateLocalRot1Attr().Set(Gf.Quatf(1))
  if not fixed:
   ind=np.argmax(abs(axis));fac=axis[ind]*(180/math.pi if rev else 1)
   if not lo-1e-7<=pos<=hi+1e-7:raise ValueError(jname)
   j.CreateAxisAttr().Set('XYZ'[ind]);j.CreateLowerLimitAttr().Set(float(min(lo*fac,hi*fac)));j.CreateUpperLimitAttr().Set(float(max(lo*fac,hi*fac)))
   typ='angular' if rev else 'linear';dr=P.DriveAPI.Apply(j.GetPrim(),typ)
   dr.CreateTypeAttr().Set('force');dr.CreateStiffnessAttr().Set(float(K));dr.CreateDampingAttr().Set(float(D));dr.CreateMaxForceAttr().Set(float(eff));dr.CreateTargetPositionAttr().Set(float(pos*fac))
   j.GetPrim().CreateAttribute('physxJoint:maxJointVelocity',Sdf.ValueTypeNames.Float,custom=False).Set(float(speed*abs(fac)))
   j.GetPrim().AddAppliedSchema('PhysxJointAPI')
   j.GetPrim().AddAppliedSchema('PhysicsJointStateAPI:'+typ)
   j.GetPrim().CreateAttribute('state:'+typ+':physics:position',Sdf.ValueTypeNames.Float,custom=False).Set(float(pos*fac))
   A=A@(tf([0,0,0],rot(axis,pos)) if rev else tf(axis*pos))
  B=T[n]=T[parent]@A
  if build:
   G.Xformable(p).AddTranslateOp();G.Xformable(p).AddOrientOp(G.XformOp.PrecisionFloat)
  p.GetAttribute('xformOp:translate').Set(Gf.Vec3d(*B[:3,3].tolist()));p.GetAttribute('xformOp:orient').Set(quat(B[:3,:3]))
  return p
 slide=add('slide_mount','base_link',tf([-.179,.0015,1.263774],np.diag([-1,-1,1])),'prismatic',np.array([0.,0.,1.]),-opts['travel_m'],0,opts['lift_N'],opts['lift_m_s'],-opts['drop_m'],opts['lift_K'],opts['lift_D'],'lift_joint')
 mass(slide,*box(opts['slide_kg'],opts['slide_com'],opts['slide_size']))
 cfg['expected']={}
 for j in u.findall('joint'):
  n=j.find('child').get('link');parent=j.find('parent').get('link');name=j.get('name')
  if n.endswith('_tcp'):continue
  kind=j.get('type');a=np.array([0.,0.,1.]);lo=hi=eff=v=pos=K=D=0
  left='_left_' in n
  if kind!='fixed':
   a=xyz(j.find('axis'),'xyz');lo,hi,eff,v=[float(j.find('limit').get(k)) for k in ('lower','upper','effort','velocity')]
   if kind=='revolute':
    i=int(name[-1])-1;pos=math.radians(opts['poses_deg'][cfg['pose']][int(not left)][i]);K=opts['angular_K'][i];D=opts['angular_D'][i]
   else:pos=opts['finger_m'];K=20000;D=100
  p=add(n,parent,origin(j.find('origin')),kind,a,lo,hi,eff,v,pos,K,D,name)
  e=u.find("link[@name='%s']/inertial"%n);o=origin(e.find('origin'));m=float(e.find('mass').get('value'))
  I=np.array([[float(e.find('inertia').get('i'+''.join(sorted(x+y)))) for x in 'xyz'] for y in 'xyz'])
  items=[(m,o[:3,3],o[:3,:3]@I@o[:3,:3].T)]
  if n.endswith('_hand'):
   load=cfg['L' if left else 'R'];items.append(box(load,[0,0,.095],[.05]*3))
   cfg['expected']['left' if left else 'right']=(T[n][:3,3]*[-1000,-1000,1000]).tolist()
  mass(p,*combine(items))
 return T
