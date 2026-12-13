# Genera worlds/artemisa_centro_transformacion.wbt  (ejes: X este, Y norte, Z arriba; metros)
import numpy as np, sys
out=sys.argv[1]
N=[0]; L=[]
def uid(p): N[0]+=1; return "%s_%02d"%(p,N[0])
def aa_from_R(R):
    ang=np.arccos(np.clip((np.trace(R)-1)/2,-1,1))
    if ang<1e-6: return (0,0,1,0)
    if abs(ang-np.pi)<1e-5:
        A=(R+np.eye(3))/2; i=int(np.argmax(np.diag(A))); ax=A[:,i]/np.sqrt(A[i,i]); return (*ax,np.pi)
    ax=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*np.sin(ang)); return (*ax,ang)
f=lambda v:" ".join("%.5g"%x for x in v)
def pbr(color,rough=0.6,metal=0.0,emis=None,tex=None,transp=None):
    s="PBRAppearance { baseColor %s roughness %g metalness %g"%(f(color),rough,metal)
    if tex: s+=' baseColorMap ImageTexture { url [ "textures/%s" ] }'%tex
    if emis: s+=" emissiveColor %s emissiveIntensity %g"%(f(emis[0]),emis[1])
    if transp: s+=" transparency %g"%transp
    return s+" }"
def box(pos,size,color,name=None,col=True,rot=None,**kw):
    """Caja. col=True -> Solid con colision; col=False -> solo visual."""
    r=("  rotation %s\n"%f(rot)) if rot else ""
    shape="Shape { appearance %s geometry Box { size %s } }"%(pbr(color,**kw),f(size))
    if col:
        L.append('Solid {\n  translation %s\n%s  children [ %s ]\n  name "%s"\n  boundingObject Box { size %s }\n}'%(f(pos),r,shape,uid(name or "caja"),f(size)))
    else:
        L.append('Pose {\n  translation %s\n%s  children [ %s ]\n}'%(f(pos),r,shape))
def cyl(pos,radius,height,color,name=None,col=False,rot=None,**kw):
    r=("  rotation %s\n"%f(rot)) if rot else ""
    shape="Shape { appearance %s geometry Cylinder { radius %g height %g } }"%(pbr(color,**kw),radius,height)
    if col:
        L.append('Solid {\n  translation %s\n%s  children [ %s ]\n  name "%s"\n  boundingObject Cylinder { radius %g height %g }\n}'%(f(pos),r,shape,uid(name or "cil"),radius,height))
    else:
        L.append('Pose {\n  translation %s\n%s  children [ %s ]\n}'%(f(pos),r,shape))
def cartel(pos,normal,w,h,tex,emis=None):
    """Plano vertical con textura, mirando hacia 'normal' (vector horizontal)."""
    n=np.array(normal,float); n/=np.linalg.norm(n); u=np.array([0,0,1.0]); r=np.cross(u,n)
    R=np.column_stack([r,u,n])
    e=(' emissiveColorMap ImageTexture { url [ "textures/%s" ] } emissiveColor 1 1 1 emissiveIntensity %g'%(tex,emis)) if emis else ""
    L.append('Pose {\n  translation %s\n  rotation %s\n  children [ Shape { appearance PBRAppearance { baseColor 1 1 1 roughness 0.7 metalness 0 baseColorMap ImageTexture { url [ "textures/%s" ] }%s } geometry Plane { size %g %g } } ]\n}'%(f(np.array(pos)+n*0.003),f(aa_from_R(R)),tex,e,w,h))
def com(t): L.append("# ---- %s ----"%t)

GRIS_MURO=(0.82,0.82,0.78); GRIS_CELDA=(0.80,0.82,0.83); VERDE_TRAFO=(0.30,0.42,0.36); AMARILLO=(0.98,0.80,0.0); COBRE=(0.72,0.45,0.20); PORCELANA=(0.45,0.22,0.12)
X0,X1,Y0,Y1,H,T=-3.5,3.5,-2.5,2.5,2.6,0.2

com("Recinto del centro de transformacion (7 x 5 m, sin techo para poder verlo)")
box(((X0+X1)/2,Y1+T/2,H/2),(X1-X0+2*T,T,H),GRIS_MURO,"muro_norte",rough=0.9)
box((X0-T/2,0,H/2),(T,Y1-Y0,H),GRIS_MURO,"muro_oeste",rough=0.9)
box((X1+T/2,0,H/2),(T,Y1-Y0,H),GRIS_MURO,"muro_este",rough=0.9)
PX0,PX1=-0.7,0.7   # hueco de la puerta (1,4 m)
box(((X0-T+PX0)/2,Y0-T/2,H/2),(PX0-(X0-T),T,H),GRIS_MURO,"muro_sur_izq",rough=0.9)
box(((X1+T+PX1)/2,Y0-T/2,H/2),((X1+T)-PX1,T,H),GRIS_MURO,"muro_sur_der",rough=0.9)
box((0,Y0-T/2,(H+2.2)/2),(PX1-PX0,T,H-2.2),GRIS_MURO,"dintel",rough=0.9)
# hojas de la puerta abiertas hacia fuera
box((PX0-0.02,Y0-T-0.35,1.1),(0.04,0.7,2.2),(0.35,0.37,0.38),"puerta_izq",metal=0.6,rough=0.4)
box((PX1+0.02,Y0-T-0.35,1.1),(0.04,0.7,2.2),(0.35,0.37,0.38),"puerta_der",metal=0.6,rough=0.4)
cartel((PX0-0.04,Y0-T-0.35,1.5),(-1,0,0),0.42,0.42,"riesgo_electrico.png")
cartel((-1.6,Y0-T,1.6),(0,-1,0),1.0,0.5,"alta_tension.png")
cartel((1.6,Y0-T,1.6),(0,-1,0),0.5,0.5,"riesgo_electrico.png")

com("Transformador de potencia T1 (630 kVA, 20 kV / 420 V) en su celda, tras la barrera")
TX,TY=2.35,0.75
box((TX,TY,0.08),(0.95,1.55,0.06),(0.15,0.15,0.15),"trafo_bastidor",metal=0.7,rough=0.5)
for sx in (-0.33,0.33):
    for sy in (-0.6,0.6): cyl((TX+sx,TY+sy,0.06),0.06,0.05,(0.1,0.1,0.1),rot=(0,1,0,1.5708))
box((TX,TY,0.70),(0.75,1.35,1.10),VERDE_TRAFO,"trafo_cuba",metal=0.3,rough=0.5)
box((TX,TY,1.275),(0.85,1.45,0.05),VERDE_TRAFO,"trafo_tapa",metal=0.3,rough=0.5)
for i in range(12):                       # aletas de refrigeracion a ambos lados
    y=TY-0.60+i*0.109
    for sx in (-1,1): box((TX+sx*0.475,y,0.70),(0.20,0.012,0.95),VERDE_TRAFO,col=False,metal=0.4,rough=0.5)
for i,dy in enumerate((-0.40,0.0,0.40)):  # pasatapas de MT (porcelana)
    cyl((TX+0.18,TY+dy,1.48),0.045,0.36,PORCELANA,rough=0.3)
    for k in range(4): cyl((TX+0.18,TY+dy,1.36+k*0.08),0.075,0.02,PORCELANA,rough=0.3)
    cyl((TX+0.18,TY+dy,1.69),0.018,0.07,COBRE,metal=1,rough=0.3)
for i,dy in enumerate((-0.45,-0.15,0.15,0.45)):   # bornas de BT; la de la fase L2 es el punto caliente
    caliente=(i==2)
    cyl((TX-0.22,TY+dy,1.37),0.035,0.14,(0.55,0.55,0.5),rough=0.4)
    box((TX-0.22,TY+dy,1.47),(0.10,0.05,0.06),COBRE,col=False,metal=1,rough=0.3,emis=((1,0.22,0.0),2.5) if caliente else None)
cyl((TX+0.05,TY,1.62),0.13,1.0,VERDE_TRAFO,rot=(1,0,0,1.5708),metal=0.3,rough=0.5)   # deposito de expansion
for dy in (-0.4,0.4): box((TX+0.05,TY+dy,1.40),(0.04,0.04,0.22),VERDE_TRAFO,col=False,metal=0.3,rough=0.5)
# placa de caracteristicas y senal en la cara sur de la cuba (la que no tiene aletas)
cartel((TX,TY-0.675,0.95),(0,-1,0),0.44,0.22,"placa_trafo.png")
cartel((TX,TY-0.675,0.55),(0,-1,0),0.26,0.26,"riesgo_electrico.png")
# termometro del aceite, en un soporte que sobresale de las aletas hacia el pasillo
box((TX-0.595,TY-0.50,1.05),(0.03,0.28,0.17),(0.12,0.12,0.13),col=False)
cartel((TX-0.61,TY-0.50,1.05),(-1,0,0),0.24,0.12,"display_temp.png",emis=1.2)
# cubeto de recogida de aceite (rejilla en el suelo)
box((TX,TY,0.006),(1.5,2.0,0.012),(0.22,0.22,0.22),col=False,metal=0.8,rough=0.6)

com("Barrera de proteccion de la celda del transformador (postes y barandillas amarillas)")
BX,BY=1.25,-0.75
postes=[(BX,y) for y in (-0.75,0.15,1.05,1.95,2.45)]+[(x,BY) for x in (2.0,2.75,3.45)]
for (x,y) in postes: box((x,y,0.6),(0.05,0.05,1.2),AMARILLO,"poste",rough=0.5)
for z in (0.45,0.85,1.18):
    box((BX,(BY+2.5)/2,z),(0.035,2.5-BY,0.035),AMARILLO,"barandilla",rough=0.5)
    box(((BX+3.5)/2,BY,z),(3.5-BX,0.035,0.035),AMARILLO,"barandilla",rough=0.5)
cartel((BX-0.02,0.6,0.85),(-1,0,0),0.7,0.35,"alta_tension.png")
# franja de peligro en el suelo delante de la barrera
for (px,py,sx,sy) in ((BX-0.20,(BY+2.5)/2-0.1,0.12,2.5-BY+0.2),((BX+3.5)/2-0.1,BY-0.20,3.5-BX+0.2,0.12)):
    L.append('Pose {\n  translation %s\n  children [ Shape { appearance PBRAppearance { baseColor 1 1 1 roughness 0.8 metalness 0 baseColorMap ImageTexture { url [ "textures/franjas_peligro.png" ] } textureTransform TextureTransform { scale %g %g } } geometry Box { size %g %g 0.004 } } ]\n}'%(f((px,py,0.002)),sx/0.12,sy/0.12,sx,sy))

com("Celdas de media tension (linea, linea, proteccion, medida) en el muro oeste")
CX=X0+0.42
for i,(cy_,w) in enumerate(((-0.55,0.42),(-0.10,0.42),(0.40,0.52),(0.95,0.52))):
    box((CX,cy_,0.9),(0.84,w-0.01,1.8),GRIS_CELDA,"celda_mt",metal=0.5,rough=0.4)
    fx=CX+0.42
    cartel((fx,cy_,1.15),(1,0,0),0.20,0.40,"sinoptico_celda.png")
    box((fx+0.004,cy_,0.45),(0.008,w-0.08,0.70),(0.70,0.72,0.73),col=False,metal=0.6,rough=0.35)   # tapa del compartimento de cables
    cyl((fx+0.01,cy_-0.10,1.55),0.035,0.02,(0.1,0.1,0.1),rot=(0,1,0,1.5708))                       # manometro SF6
    cyl((fx+0.012,cy_-0.10,1.55),0.028,0.02,(0.2,0.8,0.3),rot=(0,1,0,1.5708),emis=((0.1,0.8,0.2),0.6))
    for k,c in enumerate(((1,0.1,0.1),(1,0.1,0.1),(1,0.1,0.1))):                                    # indicadores de presencia de tension
        cyl((fx+0.01,cy_+0.04+k*0.045,1.55),0.012,0.02,c,rot=(0,1,0,1.5708),emis=(c,2.0))
    box((fx+0.03,cy_,0.875),(0.06,0.03,0.10),(0.1,0.1,0.1),col=False)                                # maneta
cartel((X0,1.75,1.6),(1,0,0),0.9,0.45,"alta_tension.png")
cartel((CX+0.42,0.40,1.70),(1,0,0),0.24,0.10,"display_kv.png",emis=1.2)
box((CX+0.25,0.2,0.006),(1.4,2.3,0.012),(0.15,0.15,0.16),col=False,rough=0.95)                      # alfombra aislante
for (px,py,sx,sy) in ((CX+0.42+0.62,0.2,0.12,2.3),):
    L.append('Pose {\n  translation %s\n  children [ Shape { appearance PBRAppearance { baseColor 1 1 1 roughness 0.8 metalness 0 baseColorMap ImageTexture { url [ "textures/franjas_peligro.png" ] } textureTransform TextureTransform { scale %g %g } } geometry Box { size %g %g 0.004 } } ]\n}'%(f((px,py,0.014)),sx/0.12,sy/0.12,sx,sy))

com("Cuadro de baja tension (CBT) en el muro norte: indicadores para lectura OCR y embarrado a la vista")
QX,QY=-0.9,Y1-0.25
box((QX,QY,0.95),(1.6,0.5,1.9),(0.86,0.86,0.82),"cuadro_bt",metal=0.4,rough=0.45)
fy=QY-0.25
cartel((QX-0.50,fy,1.25),(0,-1,0),0.20,0.20,"voltimetro.png")
cartel((QX-0.25,fy,1.25),(0,-1,0),0.20,0.20,"amperimetro.png")
cartel((QX-0.375,fy,1.52),(0,-1,0),0.30,0.15,"display_kv.png",emis=1.2)
cartel((QX-0.375,fy,0.55),(0,-1,0),0.26,0.26,"riesgo_electrico.png")
# compartimento del embarrado, sin tapa: pletinas de cobre y una borna recalentada
box((QX+0.40,fy-0.001,1.05),(0.62,0.008,0.90),(0.08,0.08,0.09),col=False,rough=0.9)
for k,dz in enumerate((0.25,0.0,-0.25)):
    box((QX+0.40,fy-0.02,1.05+dz),(0.56,0.012,0.05),COBRE,col=False,metal=1,rough=0.3)
    for j,dx in enumerate((-0.18,0.0,0.18)):
        caliente=(k==1 and j==2)
        box((QX+0.40+dx,fy-0.035,1.05+dz),(0.045,0.02,0.07),(0.6,0.6,0.58),col=False,metal=1,rough=0.35,emis=((1,0.2,0.0),3.0) if caliente else None)
for k in range(6): box((QX-0.60+k*0.09,fy-0.01,0.90),(0.06,0.02,0.11),(0.12,0.12,0.13),col=False)   # interruptores
box((QX,fy-0.15,0.006),(1.8,0.12,0.004),AMARILLO,col=False)

com("Bandeja de cables, banqueta aislante y pertiga")
box((0.0,Y1-0.15,2.3),(6.6,0.25,0.06),(0.6,0.6,0.6),col=False,metal=0.8,rough=0.5)
box((X0+0.15,0.0,2.3),(0.25,4.6,0.06),(0.6,0.6,0.6),col=False,metal=0.8,rough=0.5)
box((-2.2,-2.1,0.10),(0.5,0.5,0.04),(0.75,0.1,0.1),"banqueta")
for sx in (-0.2,0.2):
    for sy in (-0.2,0.2): cyl((-2.2+sx,-2.1+sy,0.04),0.03,0.08,(0.9,0.9,0.85))
cyl((-3.38,-2.3,0.9),0.015,1.8,(0.95,0.75,0.1))

head='''#VRML_SIM R2027a utf8
# Proyecto ARTEMISA - Campus Digital FP (Zaragoza) / IES Javier Garcia Tellez (Caceres) / Eiffage
# Gemelo digital v0.1: MiR200 + UR3e con camara, dentro de un centro de transformacion generico.
# Mundo generado con herramientas/genera_mundo.py: para cambiar el recinto, edita ese script y vuelve a generarlo.

EXTERNPROTO "https://raw.githubusercontent.com/cyberbotics/webots/R2027a/projects/objects/backgrounds/protos/TexturedBackground.proto"
EXTERNPROTO "https://raw.githubusercontent.com/cyberbotics/webots/R2027a/projects/objects/backgrounds/protos/TexturedBackgroundLight.proto"
EXTERNPROTO "https://raw.githubusercontent.com/cyberbotics/webots/R2027a/projects/objects/floors/protos/Floor.proto"
EXTERNPROTO "https://raw.githubusercontent.com/cyberbotics/webots/R2027a/projects/objects/factory/fire_extinguisher/protos/FireExtinguisher.proto"
EXTERNPROTO "https://raw.githubusercontent.com/cyberbotics/webots/R2027a/projects/devices/sick/protos/SickS300.proto"
EXTERNPROTO "https://raw.githubusercontent.com/cyberbotics/webots/R2027a/projects/robots/universal_robots/protos/UR3e.proto"
EXTERNPROTO "../protos/Mir200.proto"

WorldInfo {
  info [
    "ARTEMISA - inspeccion robotizada en un centro de transformacion"
    "MiR200: flechas del teclado (espacio = parar). UR3e: teclas 1 a 6 para las poses."
    "Tambien con botones: doble clic sobre el MiR200 para abrir su panel de mando."
  ]
  title "ARTEMISA - MiR200 + UR3e en centro de transformacion"
  basicTimeStep 16
  contactProperties [
    ContactProperties {
      material1 "wheel"
      softCFM 0.0001
    }
  ]
}
Viewpoint {
  orientation %s
  position %s
  exposure 1.2
}
TexturedBackground {
  texture "factory"
}
TexturedBackgroundLight {
  texture "factory"
  castShadows FALSE
}
PointLight {
  attenuation 0 0 1
  intensity 4
  location -1.5 0 2.5
}
PointLight {
  attenuation 0 0 1
  intensity 4
  location 1.8 0 2.5
}
Floor {
  size 14 12
  tileSize 2 2
  appearance PBRAppearance {
    baseColor 0.55 0.55 0.53
    roughness 0.9
    metalness 0
  }
}
FireExtinguisher {
  translation 1.05 -2.3 0
  enablePhysics FALSE
}
DEF ARTEMISA Mir200 {
  translation 0 -0.9 0
  rotation 0 0 1 1.5708
  name "MiR200"
  controller "mir200_teleop"
  window "panel_artemisa"
  frontLidarSlot [
    SickS300 {
      name "lidar_delantero"
    }
  ]
  backLidarSlot [
    SickS300 {
      name "lidar_trasero"
    }
  ]
  bodySlot [
    Emitter {
      name "radio"
      channel 1
    }
    DEF MODULO_SUPERIOR Solid {
      translation 0 0 0.201
      children [
        Shape {
          appearance PBRAppearance {
            baseColor 0.2 0.22 0.24
            roughness 0.5
            metalness 0.4
          }
          geometry Box {
            size 0.6 0.44 0.4
          }
        }
        Pose {
          translation -0.301 0 0.02
          rotation 0.57735 -0.57735 -0.57735 2.0944
          children [
            Shape {
              appearance PBRAppearance {
                baseColor 1 1 1
                roughness 0.7
                metalness 0
                baseColorMap ImageTexture {
                  url [
                    "textures/riesgo_electrico.png"
                  ]
                }
              }
              geometry Plane {
                size 0.2 0.2
              }
            }
          ]
        }
        DEF BRAZO UR3e {
          translation 0.16 0 0.2
          name "UR3e"
          controller "ur3e_inspeccion"
          selfCollision FALSE
          staticBase FALSE
          toolSlot [
            Receiver {
              name "radio"
              channel 1
            }
            DEF CAMARA Camera {
              translation 0 0.06 0
              rotation 0 0 1 1.5708
              name "camara_rgb"
              fieldOfView 1
              width 640
              height 480
              children [
                Pose {
                  translation -0.03 0 0
                  children [
                    Shape {
                      appearance PBRAppearance {
                        baseColor 0.1 0.1 0.1
                        roughness 0.4
                        metalness 0.2
                      }
                      geometry Box {
                        size 0.05 0.07 0.05
                      }
                    }
                  ]
                }
              ]
            }
          ]
        }
      ]
      name "modulo_superior"
      boundingObject Box {
        size 0.6 0.44 0.4
      }
      physics Physics {
        density -1
        mass 18
      }
    }
  ]
}
'''
def viewpoint(pos,target):
    pos=np.array(pos,float); fw=np.array(target,float)-pos; fw/=np.linalg.norm(fw)
    l=np.cross([0,0,1],fw); l/=np.linalg.norm(l); u=np.cross(fw,l)
    return f(aa_from_R(np.column_stack([fw,l,u]))), f(pos)
o,p=viewpoint((-1.0,-5.6,10.5),(0.0,0.0,0.5))
open(out,"w").write(head%(o,p)+"\n".join(L)+"\n")
print(len(L),"nodos de escenario")
