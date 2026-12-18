# Reference: ASTRA 1M2212, standard body. X increases toward the luggage compartment.
col=b.data.collections['Echipamente exterioare']
for s,n in sides:
 part('Suport bară față '+n,-.45,s*.15,-.08)
 box(-2.038,s*.429,.395,.216,.089,.078,metal,.011)
 box(-2.104,s*.429,.395,.021,.147,.122,trim,.01)
 for q in [-1,1]:rod((-2.125,s*.43+.052*q,.39),(-2.09,s*.43+.052*q,.39),.012,chrome,6)
 part('Reflector far '+n,-.58,s*.37,.28)
 for y,w in [(.368,.151),(.56,.211)]:
  surf(lambda t,v:(-2.014-.101*v,s*(y+w*.485*v*cos(t*tau)),.643+.083*v*sin(t*tau)),chrome,28,8)
  rod((-2.041,s*y,.643),(-1.997,s*y,.643),.022,metal)
 part('Soclu semnalizator '+n,-.43,s*.64,.21)
 rod((-2.09,s*.727,.645),(-1.966,s*.727,.645),.026,black)
 rod((-2.087,s*.727,.645),(-2.108,s*.727,.645),.016,amber)
 part('Garnitură stop '+n,.711,s*.38,.17)
 pipe([(2.101,s*y,z) for y,z in [(.29,.571),(.762,.571),(.775,.587),(.775,.763),(.758,.779),(.29,.779),(.29,.571)]],.008,rubber)
 part('Suport becuri stop '+n,.573,s*.39,.18)
 box(2.07,s*.526,.665,.039,.461,.146,black,.017)
 for j in range(4):
  y=s*(.355+j*.114)
  rod((2.067,y,.673),(2.106,y,.673),.027,alloy)
  rod((2.096,y,.673),(2.12,y,.673),.018,'fff6d2')
 part('Talpă oglindă '+n,.06,s*.83,.24)
 box(-.672,s*.773,.971,.106,.064,.073,black,.017)
 for j in range(4):box(-.669,s*(.785+.012*j),.978,.121,.005,.081,rubber,.002)
 part('Ornament montant C '+n,.11,s*.566,.29)
 for j in range(4):
  pipe([(x+.009*j,s*(y+.003),z) for x,y,z in [(.836,.656,1.33),(1.19,.779,1.027),(1.334,.8,.944)]],.006,black)
 for front in [True,False]:
  a='față' if front else 'spate'
  l,r=(-.888,.124) if front else (.14,.961)
  key='Ușă '+a+' '+n
  for x in [l,r]:
   surf(lambda u,v:(x,s*mix(.729,flank(x,.21+.657*u),v),.21+.657*u),paint,22,1)
  surf(lambda u,v:(mix(l,r,u),s*mix(.728,.8,v),.209),paint,12,1)
  surf(lambda u,v:(mix(l,r,u),s*mix(.72,.79,v),belt(mix(l,r,u))+.009),black,12,1)
  part('Față interioară ușă '+a+' '+n,.02,s*.545,.07)
  mid=(l+r)/2
  box(mid,s*.743,.544,r-l-.016,.055,.656,seat,.023)
  box(mid,s*.707,.661,r-l-.071,.021,.293,'4a5864',.009)
  box(mid-.04,s*.677,.555,r-l-.252,.072,.054,black,.022)
  box(l+.181,s*.689,.752,.159,.039,.065,ink,.016)
  box(l+.191,s*.664,.757,.121,.021,.019,alloy)
  for j in range(13):
   x=mix(l+.069,r-.069,j/12)
   box(x,s*.695,.669,.003,.006,.234,trim)
  pipe([(l+.262,s*.666,.568),(l+.19,s*.67,.689),(l+.169,s*.686,.715)],.022,black,12)
  if front:box(mid-.09,s*.684,.343,.691,.087,.121,black,.027)
  part('Macara geam '+a+' '+n,0,s*.619,.14)
  for q in [-1,1]:
   rod((mid-.193,s*.78,.54-.174*q),(mid+.193,s*.78,.54+.174*q),.012,metal)
  box(mid,s*.78,.725,.502,.022,.031,metal)
  rod((mid,s*.762,.54),(mid,s*.799,.54),.052,metal)
  part('Broască ușă '+a+' '+n,.04,s*.74,-.14)
  box(r-.046,s*.78,.713,.081,.071,.104,metal,.012)
  rod((r-.078,s*.785,.759),(r-.078,s*.785,belt(r)+.06),.007,black)
  rod((r-.079,s*.785,belt(r)+.04),(r-.079,s*.785,belt(r)+.065),.012,ink)
 key='Ramă laterală '+n
 box(.131,s*.753,.581,.066,.094,.693,black,.017)
 box(-.907,s*.741,.574,.069,.096,.686,paint,.016)

 part('Duză spălător '+n,-.13,s*.08,.78)
 x=-1.074
 box(x,s*.301,lid(x,.41)[2]+.002,.035,.02,.014,black,.006)
part('Armătură bară față',-.555,0,-.071)
box(-2.094,0,.389,.092,1.493,.114,trim,.024)
for j in range(8):box(-2.14,-.592+.169*j,.394,.006,.117,.072,ink)
part('Armătură bară spate',.575,0,-.113)
box(2.074,0,.391,.094,1.519,.119,trim,.023)
part('Cheder portbagaj',.25,0,.48)
pipe([(x,y,z) for x,y,z in [(1.459,-.671,.916),(2.051,-.671,.897),(2.06,.671,.897),(1.459,.671,.916),(1.459,-.671,.916)]],.011,rubber)
col=b.data.collections['Transmisie']
part('Traversă cutie de viteze',0,0,-.64)
for s,n in sides:
 pipe([(-.46,0,.207),(-.46,s*.138,.205),(-.46,s*.225,.236),(-.46,s*.329,.236)],.029,metal,8)
 box(-.46,s*.286,.236,.123,.114,.021,metal)
part('Tampon cutie de viteze',0,0,-.574)
box(-.46,0,.254,.123,.163,.064,black,.017)
box(-.46,0,.29,.124,.169,.012,metal)
col=b.data.collections['Habitaclu']
part('Pedalier',-.1,-.28,-.06)
for i in range(3):
 y=-.539+i*.117
 rod((-.736,y,.709),(-.611,y,.443),.012,metal)
 box(-.601,y,.454,.022,.077,.071 if i!=2 else .135,black)
for s,n in sides:
 part('Parasolar '+n,0,s*.25,.713)
 box(-.215,s*.341,1.258,.155,.458,.027,seat,.012)
part('Plafonieră',0,0,.764)
box(-.172,0,1.317,.112,.187,.028,'e9dfcc')
col=b.data.collections['Frâne și suspensie']
for x,a in ax:
 for s,n in sides:
  part('Plăcuțe frână '+a+' '+n,.163,s*.494,-.053)
  for y in [.599,.637]:
   box(x+.099,s*y,.3,.046,.014,.112,'554f4b',.006)
   box(x+.099,s*(y+(.009 if y>.61 else -.009)),.3,.05,.006,.113,black)
  part('Apărătoare disc '+a+' '+n,-.013,s*.33,.017)
  surf(lambda u,v:(x+(.046+.102*u)*cos(.48+v*5.31),s*(.576+.009*u),.3+(.046+.102*u)*sin(.48+v*5.31)),trim,3,44)
# Consistent geometry transforms are applied after bevel evaluation in export.py.
def project(k,co):
 x,y,z=co
 groupname=parts[k][0]
 side=1 if y>=0 else -1
 a=-1.3325 if x<0 else 1.3325
 d=abs(x-a)
 if groupname=='Roți':
  h=.7205 if x<0 else .7105
  rad=math.hypot(x-a,z-.3)
  q=1+max(0,rad-.198)*(.00975/.103)/max(rad,.001)
  return (a-.1235+(x-a)*q,side*(h+abs(y)-.7155),.31075+(z-.3)*q)
 if groupname=='Frâne și suspensie' and ('frână' in k or 'disc' in k or 'Butuc' in k or 'Etrier' in k or 'Amortizor' in k or 'Arc ' in k or 'inferior' in k or 'Bielete' in k or 'Traversă' in k or 'stabilizatoare' in k):
  x-=.1235;z+=.01075
 elif k.startswith(('Planetară','Diferențial','Casetă de direcție','Bieletă de direcție','Bară centrală de direcție','Amortizor direcție')):
  x-=.1235;z+=.01075
 elif k=='Arbore cardanic':
  f=max(0,(x+.252)/1.44);x-=.1235*f;z+=.01075*f
 elif k.startswith(('Pasaj interior','Lonjeron')):
  x-=.1235*min(1,max(0,(2.05-abs(x))/.36))
 elif groupname in ['Caroserie','Echipamente exterioare','Geamuri','Habitaclu']:
  if abs(y)>.57 and z<.955 and (k.startswith(('Aripă','Bandou aripă','Ușă spate','Bandou ușă spate','Mâner ușă spate','Prag','Față interioară ușă spate','Broască ușă spate','Clapetă'))):
   shift=min(1,max(0,(2.042-abs(x))/.36))
   if x>0:
    seam=interp(z,[(0,.15),(.39,.15),(.51,.126),(.628,.073),(.728,.019),(.79,0),(.95,0)])
    if x<.98:delta=seam*min(1,max(0,(x-.17)/.76))
    else:delta=mix(seam,.1235,min(1,(x-.98)/.247))
    x-=delta*shift
   elif x<-.897:
    x-=.1235*shift*min(1,(-x-.897)/.087)
  if k.startswith('Aripă față') and x<-2.007 and .534<z<.756:
   y-=side*.027*min(1,(-x-2.007)/.072)
  if k.startswith(('Bară ','Bandă protecție')):
   if abs(y)>.77:x-=.1235*max(0,min(1,(2.005-abs(x))/.282))
  if k.startswith(('Bandou ','Ușă ','Aripă ','Prag','Față interioară','Broască','Mâner ușă')):
   z+=.032*max(0,1-abs(z-.475)/.26)
 return (x,y,z)


