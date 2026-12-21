"""Granulația materialelor de interior în vizualizator.

Vizualizatorul are deja reliefuri procedurale alese după numele materialului, proiectate pe trei axe, fără UV.
Adăugăm două: `piele` pentru plasticul și vinilul interior și `chinga` pentru banda centurii.
Pasul de circa 1,1 mm al pielii vine din vederile 4 și 14 ale lui 38711, iar țesătura din 39055.
Geometria și materialele din fișier rămân neschimbate, deci USDZ nu primește relieful.
"""

# Celule Voronoi pe tor: miezuri bombate, despărțite de șanțuri. Aceeași sămânță dă mereu același relief.
LEATHER = '''piele:{tile:.026,str:.34,rmul:1.04,ramp:.16,alb:.07,gen:n=>{let e=24,t=[],h=new Float32Array(Xe*Xe),
v=new Float32Array(Xe*Xe),c=Ci(Xe,64,2,n);for(let i=0;i<e*e;i++)t.push([n()*.86+.07,n()*.86+.07,n()]);
for(let y=0;y<Xe;y++)for(let x=0;x<Xe;x++){let a=x/Xe*e,b=y/Xe*e,i=a|0,j=b|0,p=9,q=9,k=0;
for(let r=-1;r<2;r++)for(let s=-1;s<2;s++){let o=t[(j+r+e)%e*e+(i+s+e)%e],l=Math.hypot(i+s+o[0]-a,j+r+o[1]-b);
l<p?(q=p,p=l,k=o[2]):l<q&&(q=l)}let g=Math.min(1,(q-p)/.34);g=g*g*(3-2*g);
h[y*Xe+x]=g*(.42+.16*k)+c[y*Xe+x]*.12;v[y*Xe+x]=g*.8+k*.2}return{h,v}}},'''

# Boabe de 1,2 × 2,4 mm în lungul benzii, decalate cu jumătate de la un fir la altul, ca în vederile 6 și 13 din 39055.
WEB = '''chinga:{tile:.0192,str:.5,rmul:1,ramp:.16,alb:.2,gen:n=>{let h=new Float32Array(Xe*Xe),c=Ci(Xe,128,1,n);
for(let y=0;y<Xe;y++)for(let x=0;x<Xe;x++){let a=x/Xe*16,b=y/Xe*8,i=a|0,f=Math.abs(Math.sin(Math.PI*a)),
g=Math.abs(Math.sin(Math.PI*(b+(i%2)*.5)));h[y*Xe+x]=Math.pow(f,.7)*Math.pow(g,.6)*.7+c[y*Xe+x]*.06}return{h,v:h}}},'''


def patch(post, swap):
    post = swap(post, 'bx={cast:{', 'bx={'+(LEATHER+WEB).replace('\n', '')+'cast:{')
    # Primele reguli câștigă. Plasticul negru interior păstrează granulația fină de dinainte.
    return swap(post, 'sA=[[/^(vopsea|@paint)/,"paint"],',
                'sA=[[/^(vopsea|@paint)/,"paint"],[/^(plasticinterioralbastru|vinil)/,"piele"],[/^chingacentura/,"chinga"],')


def bump(bpy):
    """Același desen în scenele Blender, pe coordonatele obiectului."""
    def nodes(name, build):
        m = bpy.data.materials[name]
        m.use_nodes = True
        t = m.node_tree
        shader = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
        for n in [n for n in t.nodes if n.name.startswith('W201 relief')]:
            t.nodes.remove(n)
        make = lambda kind, label: (lambda n: (setattr(n, 'name', 'W201 relief '+label), n)[1])(t.nodes.new(kind))
        coord = make('ShaderNodeTexCoord', 'coordonate')
        height, distance = build(t, make, coord.outputs['Object'])
        b = make('ShaderNodeBump', 'bump')
        b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = 1, distance
        t.links.new(height, b.inputs['Height'])
        t.links.new(b.outputs['Normal'], shader.inputs['Normal'])

    def leather(t, make, coord):
        cells = make('ShaderNodeTexVoronoi', 'celule')
        cells.feature = 'DISTANCE_TO_EDGE'
        cells.inputs['Scale'].default_value = 800
        ramp = make('ShaderNodeMapRange', 'șanțuri')
        ramp.interpolation_type = 'SMOOTHSTEP'
        ramp.inputs['From Max'].default_value = .2
        t.links.new(coord, cells.inputs['Vector'])
        t.links.new(cells.outputs['Distance'], ramp.inputs['Value'])
        return ramp.outputs['Result'], .00006

    def web(t, make, coord):
        axes, turned = make('ShaderNodeSeparateXYZ', 'axe'), make('ShaderNodeCombineXYZ', 'rotit')
        t.links.new(coord, axes.inputs['Vector'])
        t.links.new(axes.outputs['Z'], turned.inputs['X'])
        t.links.new(axes.outputs['X'], turned.inputs['Y'])
        cells = make('ShaderNodeTexBrick', 'boabe')
        cells.offset = .5
        for key, value in dict(zip(('Scale', 'Mortar Size', 'Mortar Smooth', 'Brick Width', 'Row Height'),
                                   (1, .0003, 1, .0024, .0012))).items():
            cells.inputs[key].default_value = value
        t.links.new(turned.outputs['Vector'], cells.inputs['Vector'])
        invert = make('ShaderNodeMath', 'relief')
        invert.operation = 'SUBTRACT'
        invert.inputs[0].default_value = 1
        t.links.new(cells.outputs['Fac'], invert.inputs[1])
        return invert.outputs['Value'], .00015

    nodes('Plastic interior albastru', leather)
    nodes('Plastic interior albastru mat', leather)
    nodes('Chingă centură', web)
