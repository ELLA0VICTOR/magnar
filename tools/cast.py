# The four fighters: body recipe, colours and what grows or hangs on them. All shapes come from MakeHuman's CC0 targets.
from recipes import body
from mh import both
def add(r,plain,sides={}):
    r=dict(r); r.update(plain)
    for k,w in sides.items(): r.update(both(k,w))
    return r
KORR=add(body('male',{'caucasian':.90,'african':.10},{'max':1},{'average':.55,'max':.45},.42,.85,old=.10),
 {'torso/torso-muscle-pectoral-incr':.55,'torso/torso-muscle-dorsi-incr':.85,'torso/torso-vshape-incr':.25,'neck/neck-scale-horiz-incr':.60,'neck/neck-scale-depth-incr':.45,'head/head-square':.35,'head/head-rectangular':.20,'chin/chin-width-incr':.35,'chin/chin-prominent-incr':.35,'chin/chin-bones-incr':.60,'chin/chin-cleft-incr':.35,
  'nose/nose-scale-horiz-decr':.15,'nose/nose-hump-incr':.12,'eyebrows/eyebrows-trans-down':.35,'eyebrows/eyebrows-trans-forward':.45,'eyebrows/eyebrows-angle-down':.20,'mouth/mouth-scale-horiz-incr':.15},
 {'cheek/*-cheek-bones-incr':.50,'cheek/*-cheek-inner-decr':.45,'armslegs/*-upperarm-muscle-incr':.55,'armslegs/*-lowerarm-muscle-incr':.75,'armslegs/*-upperarm-shoulder-muscle-incr':.8,'armslegs/*-hand-scale-incr':.6,'armslegs/*-lowerleg-muscle-incr':.3,'armslegs/*-upperleg-muscle-incr':.3,'eyes/*-eye-height2-decr':.15})
SEFA=add(body('female',{'african':.48,'caucasian':.52},{'max':.75,'average':.25},{'average':.55,'min':.45},.15,.95),
 {'breast/female-young-averagemuscle-averageweight-mincup-maxfirmness':.6,'head/head-oval':.65,'chin/chin-triangle':.35,'chin/chin-prominent-incr':.10,'nose/nose-scale-horiz-decr':.35,'nose/nose-hump-decr':.25,'nose/nose-point-up':.15,'mouth/mouth-upperlip-volume-incr':.25,'mouth/mouth-lowerlip-volume-incr':.25,'eyebrows/eyebrows-angle-up':.25,'neck/neck-scale-horiz-decr':.30},
 {'cheek/*-cheek-bones-incr':.55,'cheek/*-cheek-inner-decr':.20,'eyes/*-eye-corner2-up':.35,'eyes/*-eye-scale-incr':.25,'armslegs/*-upperarm-muscle-incr':.3,'armslegs/*-lowerarm-muscle-incr':.3,'armslegs/*-upperleg-muscle-incr':.35,'armslegs/*-hand-scale-incr':.2})
KESH=add(body('male',{'asian':.65,'caucasian':.35},{'max':.6,'average':.4},{'average':.5,'min':.5},.34,1.0,old=.08),
 {'torso/torso-vshape-incr':.4,'neck/neck-scale-vert-incr':.25,'neck/neck-scale-horiz-incr':.25,'head/head-rectangular':.30,'chin/chin-width-incr':.20,'chin/chin-prominent-incr':.25,'chin/chin-bones-incr':.50,'nose/nose-scale-vert-incr':.1,'nose/nose-width1-decr':.2,'nose/nose-scale-horiz-decr':.2,'eyebrows/eyebrows-trans-forward':.30,'eyebrows/eyebrows-trans-down':.35,'mouth/mouth-scale-horiz-incr':.1},
 {'cheek/*-cheek-bones-incr':.60,'cheek/*-cheek-inner-decr':.45,'eyes/*-eye-corner2-up':.30,'eyes/*-eye-scale-incr':.10,'armslegs/*-lowerarm-muscle-incr':.3})
VARA=add(body('female',{'caucasian':1.},{'max':1.},{'average':.8,'max':.2},.38,.95),
 {'breast/female-young-averagemuscle-averageweight-mincup-maxfirmness':.5,'torso/torso-muscle-dorsi-incr':.4,'head/head-oval':.60,'chin/chin-triangle':.30,'chin/chin-prominent-incr':.15,'chin/chin-bones-incr':.2,'nose/nose-hump-decr':.10,'nose/nose-point-up':.25,'nose/nose-scale-horiz-decr':.15,'neck/neck-scale-horiz-decr':.15,'eyebrows/eyebrows-angle-up':.20,'mouth/mouth-upperlip-volume-incr':.35,'mouth/mouth-lowerlip-volume-incr':.35},
 {'cheek/*-cheek-bones-incr':.60,'cheek/*-cheek-inner-decr':.35,'eyes/*-eye-corner2-up':.3,'eyes/*-eye-scale-incr':.30,'armslegs/*-upperarm-muscle-incr':.5,'armslegs/*-lowerarm-muscle-incr':.45,'armslegs/*-upperarm-shoulder-muscle-incr':.4,'armslegs/*-upperleg-muscle-incr':.4,'armslegs/*-hand-scale-incr':.25})
CAST={
 'korr':dict(recipe=KORR,big=1,puff=.064,shrink=-.17,bend=.06,waist=0,boot=.44,skin=((190,138,108),(190,98,76),(112,70,52),(222,176,146)),lip=(156,88,76),lipamt=.40,hair=(40,28,21),scalp='shaved',beard=.62,brow=1.1,eye=(96,120,122),pants=((126,18,20),(44,5,8),(170,48,42)),top=None,extra=('beard',)),
 'sefa':dict(recipe=SEFA,big=0,puff=.050,shrink=-.14,bend=.05,waist=.02,boot=.46,skin=((138,88,62),(150,72,52),(76,44,32),(184,128,94)),lip=(146,62,58),lipamt=.78,hair=(20,14,13),scalp='long',long=((16,11,10),(58,40,31)),beard=0,brow=1.,eye=(120,74,26),pants=((24,34,62),(7,10,20),(66,84,124)),top='suit',extra=()),
 'kesh':dict(recipe=KESH,big=1,puff=.055,shrink=-.14,bend=.05,waist=.01,boot=.46,skin=((198,152,120),(188,104,82),(122,80,60),(228,190,160)),lip=(168,110,98),lipamt=.4,hair=(28,24,27),scalp='long',long=((14,12,16),(62,58,70)),beard=0,brow=1.1,eye=(60,44,36),pants=((34,28,36),(10,8,12),(82,72,88)),top='coat',extra=()),
 'vara':dict(recipe=VARA,big=0,puff=.050,shrink=-.14,bend=.05,waist=.02,boot=.45,skin=((214,164,138),(204,104,84),(140,86,70),(240,200,178)),lip=(178,90,82),lipamt=.7,hair=(120,54,28),scalp='long',long=((76,24,10),(176,82,38)),beard=0,brow=.9,eye=(120,164,178),pants=((42,44,46),(12,13,14),(92,96,96)),top='hide',extra=()),
}
