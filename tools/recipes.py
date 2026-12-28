from mh import both
def body(sex,race,mus,wt,height,prop,old=0):
    r={}; yo=[('young',1-old)]+([('old',old)] if old else [])
    for rc,rw in race.items():
        for a,aw in yo: r[f'macrodetails/{rc}-{sex}-{a}']=rw*aw
    for m,mw in mus.items():
        for w,ww in wt.items():
            for a,aw in yo:
                r[f'macrodetails/universal-{sex}-{a}-{m}muscle-{w}weight']=mw*ww*aw
                h='max' if height>0 else 'min'; r[f'macrodetails/height/{sex}-{a}-{m}muscle-{w}weight-{h}height']=mw*ww*aw*abs(height)
                r[f'macrodetails/proportions/{sex}-{a}-{m}muscle-{w}weight-idealproportions']=mw*ww*aw*prop
    return r
TARN=body('male',{'caucasian':.75,'african':.25},{'max':1},{'average':.85,'max':.15},.25,.9,old=.25)
TARN.update({'torso/torso-muscle-pectoral-incr':.5,'torso/torso-muscle-dorsi-incr':.7,'torso/torso-vshape-incr':.35,'neck/neck-scale-horiz-incr':.45,'neck/neck-scale-depth-incr':.35,
 'head/head-square':.55,'head/head-rectangular':.25,'chin/chin-width-incr':.55,'chin/chin-prominent-incr':.45,'chin/chin-bones-incr':.5,'chin/chin-cleft-incr':.5,'nose/nose-hump-incr':.5,'nose/nose-scale-horiz-incr':.35,'nose/nose-width1-incr':.4,
 'forehead/forehead-nubian-incr':.25,'eyebrows/eyebrows-trans-down':.5,'eyebrows/eyebrows-trans-forward':.6,'eyebrows/eyebrows-angle-down':.45,'asym/asym-nose-1-l':.6,'mouth/mouth-scale-horiz-incr':.3,'mouth/mouth-angles-down':.35,'mouth/mouth-upperlip-volume-decr':.3})
for k,w in {'cheek/*-cheek-bones-incr':.6,'cheek/*-cheek-inner-decr':.5,'armslegs/*-upperarm-muscle-incr':.35,'armslegs/*-lowerarm-muscle-incr':.55,'armslegs/*-upperarm-shoulder-muscle-incr':.5,'armslegs/*-hand-scale-incr':.35,'armslegs/*-lowerleg-muscle-incr':.3,'armslegs/*-upperleg-muscle-incr':.25,'eyes/*-eye-scale-decr':.2,'eyes/*-eye-height2-decr':.35,'eyes/*-eye-bag-incr':.4}.items(): TARN.update(both(k,w))
SEFA=body('female',{'african':.8,'asian':.2},{'max':.75,'average':.25},{'average':.55,'min':.45},.15,.95)
SEFA.update({'breast/female-young-averagemuscle-averageweight-mincup-maxfirmness':.6,'head/head-oval':.6,'chin/chin-triangle':.35,'chin/chin-prominent-incr':.2,'chin/chin-bones-incr':.3,'nose/nose-scale-horiz-decr':.25,'nose/nose-hump-decr':.2,
 'mouth/mouth-upperlip-volume-incr':.3,'mouth/mouth-lowerlip-volume-incr':.3,'eyebrows/eyebrows-angle-up':.35,'eyebrows/eyebrows-trans-down':.2,'neck/neck-scale-horiz-decr':.15})
for k,w in {'cheek/*-cheek-bones-incr':.75,'cheek/*-cheek-inner-decr':.35,'eyes/*-eye-corner2-up':.5,'eyes/*-eye-scale-incr':.15,'armslegs/*-upperarm-muscle-incr':.3,'armslegs/*-lowerarm-muscle-incr':.3,'armslegs/*-upperleg-muscle-incr':.35,'armslegs/*-hand-scale-incr':.2}.items(): SEFA.update(both(k,w))
