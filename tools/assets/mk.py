from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
F='node_modules/@fontsource/urbanist/files/urbanist-%s-900-normal.woff2'
fonts=[TTFont(F%'latin'),TTFont(F%'latin-ext')]
def text_path(txt,x,y,size,track=0):
    out=[];cx=x
    for ch in txt:
        if ch==' ':
            f=fonts[0];cx+=f['hmtx']['space'][0]*size/f['head'].unitsPerEm+track;continue
        for f in fonts:
            cmap=f.getBestCmap()
            if ord(ch) in cmap: break
        g=cmap[ord(ch)];gs=f.getGlyphSet();upm=f['head'].unitsPerEm;sc=size/upm
        pen=SVGPathPen(gs)
        gs[g].draw(TransformPen(pen,(sc,0,0,-sc,cx,y)))
        out.append(pen.getCommands());cx+=f['hmtx'][g][0]*sc+track
    return ' '.join(out),cx-x
star=open('star.d').read()
# star bbox ~ (540,418)-(709,579); center (624.5,498.5), size ~170
def starg(cx,cy,s,col,rot=0):
    k=s/170
    return f'<path d="{star}" fill="{col}" transform="translate({cx},{cy}) rotate({rot}) scale({k}) translate(-624.5,-498.5)"/>'
def logo(bg,fg,acc,fname,w=820,h=240):
    t1,w1=text_path('BİRLİKTE',250,112,92,2)
    t2,w2=text_path('GEL',250,206,92,2)
    body=(starg(105,120,150,fg,0)+starg(165,140,150,acc,18))
    bgr=f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ''
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{bgr}{body}<path d="{t1}" fill="{fg}"/><path d="{t2}" fill="{acc}"/></svg>'
    open(fname,'w').write(svg); print(fname,w1,w2)
logo('#000000','#E0DBBA','#E4452F','birlikte-gel-dark.svg')
logo(None,'#000000','#E4452F','birlikte-gel-light.svg')
# mark only (for other languages)
mk=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 270 240">{starg(105,120,150,"#E0DBBA",0)}{starg(165,140,150,"#E4452F",18)}</svg>'
open('birlikte-gel-mark.svg','w').write(mk)
