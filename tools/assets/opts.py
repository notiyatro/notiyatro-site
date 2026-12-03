from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
N='node_modules/@fontsource/%s/files/%s-%s-%s.woff2'
def fl(name,w,st): return [TTFont(N%(name,name,s,w+'-'+st)) for s in ('latin','latin-ext')]
OPTS={
 'A':('Fraunces',fl('fraunces','600','italic')),
 'B':('DM Serif Display',fl('dm-serif-display','400','italic')),
 'C':('Bricolage Grotesque',fl('bricolage-grotesque','600','normal')),
 'D':('Caveat Brush',fl('caveat-brush','400','normal')),
 'E':('Permanent Marker',[TTFont('/home/claude/notiyatro/img/fonts/permanent-marker.woff2')]),
 'F':('Young Serif',fl('young-serif','400','normal')),
}
def tp(fonts,txt,x,y,size):
    out=[];cx=x
    for ch in txt:
        for f in fonts:
            cm=f.getBestCmap()
            if ord(ch) in cm: break
        g=cm[ord(ch)];gs=f.getGlyphSet();sc=size/f['head'].unitsPerEm
        pen=SVGPathPen(gs);gs[g].draw(TransformPen(pen,(sc,0,0,-sc,cx,y)))
        out.append(pen.getCommands());cx+=f['hmtx'][g][0]*sc
    return ' '.join(out),cx-x
star=open('star.d').read()
def sg(cx,cy,s,col,rot=0,stroke=None,sw=0):
    k=s/170;st=f' stroke="{stroke}" stroke-width="{sw/k}" paint-order="stroke"' if stroke else ''
    return f'<path d="{star}" fill="{col}"{st} transform="translate({cx},{cy}) rotate({rot}) scale({k}) translate(-624.5,-498.5)"/>'
def mark(): return sg(105,120,150,'#E0DBBA')+sg(165,140,150,'#E4452F',18,'#000',7)
def logo(key,fname,label=True):
    name,fonts=OPTS[key]
    t1,_=tp(fonts,'Birlikte',250,112,100); t2,_=tp(fonts,'Gel',250,212,100)
    lab=f'<text x="590" y="225" font-family="sans-serif" font-size="16" fill="#777" text-anchor="end">{key} · {name}</text>' if label else ''
    open(fname,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 240" width="600" height="240"><rect width="600" height="240" fill="#000"/>{mark()}<path d="{t1}" fill="#E0DBBA"/><path d="{t2}" fill="#E4452F"/>{lab}</svg>')
if __name__=='__main__':
    for k in OPTS: logo(k,f'opt{k}.svg')
