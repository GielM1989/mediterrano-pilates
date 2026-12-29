#!/usr/bin/env python3
"""Versterkt 3 bestaande ES-pagina's (sokkengids, tote-blog, vaso térmico) op zoekwoorden met volume (Ubersuggest 29-12-2026). Alleen bestaande feiten. Idempotent via data-mp-es2."""
import re, json, os, html, sys
H=os.path.dirname(os.path.abspath(__file__)); S=os.path.abspath(os.path.join(H,"..","..","..","site"))
sys.path.insert(0,H)
e=lambda t: html.escape(t,quote=False)
P="max-width:none;color:#4c554d;margin-bottom:18px"
A='style="color:var(--terra-2);text-decoration:underline"'
MOB='<style>@media(max-width:600px){[data-mp-tbl] th,[data-mp-tbl] td{padding:8px 5px!important;font-size:.8rem;hyphens:auto}}</style>'
def table(h2,cols,rows):
    th="".join(f'<th style="text-align:left;padding:10px 12px;border-bottom:2px solid var(--line)">{e(c)}</th>' for c in cols) if cols else ""
    head=f"<thead><tr>{th}</tr></thead>" if cols else ""
    trs="".join("<tr>"+"".join(f'<td style="padding:10px 12px;border-bottom:1px solid var(--line);{"font-weight:700;" if j==0 else ""}">{e(c)}</td>' for j,c in enumerate(r))+"</tr>" for r in rows)
    return f'\n    <h2 style="margin-top:44px">{e(h2)}</h2>\n    {MOB}\n    <div data-mp-tbl style="overflow-x:auto;margin-bottom:18px"><table style="width:100%;border-collapse:collapse;font-size:.95rem;background:#fff;border-radius:14px;color:#2a3a2f">{head}<tbody>{trs}</tbody></table></div>\n'
def add_faq(h,faq):
    i=h.index('<div class="faq">'); k=h.index('    </div>\n  </div>\n</div>',i); n=h[i:k].count("<details>")
    add="".join(f'      <details>\n        <summary><span class="qn">{n+1+x:02d}</span>{e(q)}</summary>\n        <p>{e(a)}</p>\n      </details>\n' for x,(q,a) in enumerate(faq))
    h=h[:k]+add+h[k:]
    def ld(m):
        o=json.loads(m.group(1))
        if o.get("@type")!="FAQPage": return m.group(0)
        o["mainEntity"]+= [{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]
        return '<script type="application/ld+json">\n'+json.dumps(o,ensure_ascii=False,indent=2)+"\n</script>"
    h2=re.sub(r'<script type="application/ld\+json">\s*([\s\S]*?)\s*</script>',ld,h); assert h2!=h; return h2
def before_h2(h,h2text,ins):
    i=h.index(h2text); i=h.rindex("<h2",0,i); return h[:i].rstrip(" ")+ins.lstrip("\n")+"\n    "+h[i:]
def run(page,fn):
    p=f"{S}/{page}/index.html"; h=open(p,encoding="utf-8").read()
    if "data-mp-es2" in h: print("al gedaan",page); return
    h=fn(h).replace("<body","<body data-mp-es2",1) if "<body " in h or "<body>" in h else fn(h)
    for s in re.findall(r'<script type="application/ld\+json">(.*?)</script>',h,re.S): json.loads(s)
    open(p,"w",encoding="utf-8").write(h); print("ok",page)

def gids(h):
    sec=(f'\n    <h2 style="margin-top:44px">Qué calcetines de pilates elegir según la clase</h2>\n'
         f'    <p style="{P}">Para pilates en esterilla y en reformer, el calcetín es el mismo: suela de agarre en toda la planta y caña media. En el reformer es donde más se nota, porque el pie trabaja sobre la barra de pies y las plataformas; lo explicamos en la guía de <a href="/blog/calcetines-pilates-reformer/" {A}>calcetines para pilates reformer</a>. En yoga, muchas personas practican descalzas y el calcetín se usa sobre todo por comodidad o higiene: mira la guía de <a href="/blog/calcetines-yoga-antideslizantes/" {A}>calcetines de yoga antideslizantes</a>. En barre, el mismo calcetín sirve para la barra y el suelo: aquí tienes los <a href="/merchandising-estudios-barre/" {A}>calcetines de barre con logo</a>.</p>\n')
    tb=table("Descalzo, calcetín normal o calcetín antideslizante",["","Descalzo","Calcetín normal","Calcetín antideslizante"],
             [["Agarre en el reformer y la esterilla","No está garantizado","Resbala más que el pie descalzo","Sí, con suela de PVC o silicona"],["Higiene","No siempre se permite","Sí","Sí"],["Con el logo de tu estudio","No","No","Sí, tejido o bordado"]])
    h=before_h2(h,">Cómo conseguirlos con el logo de tu estudio<",sec+tb)
    old="El precio exacto por par, con un ejemplo de cálculo, está en"
    assert old in h
    h=h.replace(old,"Ejemplo para España: compra a 6,95 € el par sin IVA y venta entre 14,95 y 17,95 € con IVA incluido, es decir, unos 5,41–7,88 € de margen por par después del IVA. El cálculo completo está en",1)
    return add_faq(h,[("¿Qué calcetines se usan para pilates?","Calcetines antideslizantes con una suela de agarre de PVC o silicona en toda la planta del pie y, mejor, de caña media. Evitan que el pie resbale en el reformer o en la esterilla."),
                      ("¿Sirven los mismos calcetines para pilates, yoga y barre?","Sí. El mismo calcetín antideslizante sirve para pilates en esterilla y en reformer, para yoga y para barre."),
                      ("¿Cuánto gana un estudio por cada par?","Ejemplo para España: compra a 6,95 € el par sin IVA y venta entre 14,95 y 17,95 € con IVA incluido, es decir, unos 5,41–7,88 € de margen por par después del IVA.")])
def tote(h):
    tb=table("La tote bag personalizada, en resumen",None,
             [["Material","Algodón, pensada para el uso diario"],["Logo","A tu estilo: discreto en una esquina o grande sobre toda la bolsa"],["Color","Lo más fiel posible al código Pantone de tu marca"],["Pedido mínimo","50 unidades"],["Precio de compra","Unos 7,45 € sin IVA por unidad"],["Precio de venta recomendado","14,95–19,95 € IVA incluido"],["Margen","Unos 4,91–9,04 € por unidad después del IVA (aproximadamente un 40–55%)"],["Boceto","Gratis, en 24 horas, sin compromiso"],["Envío","Gratis a toda Europa"]])
    sec=(f'\n    <h2 style="margin-top:44px">Tres formas de usarla en tu estudio</h2>\n'
         f'    <p style="{P}">La primera, venderla en recepción junto a los calcetines antideslizantes. La segunda, incluirla en un <a href="/blog/pack-de-bienvenida-alumnas-nuevas-pilates/" {A}>pack de bienvenida para alumnas nuevas</a>. La tercera, ofrecerla como conjunto con los <a href="/calcetines-antideslizantes-personalizados/" {A}>calcetines con tu logo</a>: la bolsa sale del estudio y los calcetines vuelven a clase.</p>\n')
    h=before_h2(h,">Qué es una tote bag personalizada y por qué la piden tus alumnas<",tb)
    h=before_h2(h,">Precio y cantidad mínima<",sec)
    return add_faq(h,[("¿Puedo ver el diseño antes de hacer el pedido?","Sí. Recibes un boceto gratis con tu logo en 24 horas y apruebas el diseño antes de que se produzca nada."),
                      ("¿Dónde va el logo en la tote bag?","A tu estilo: discreto en una esquina o grande sobre toda la bolsa, en un color lo más fiel posible al código Pantone de tu marca.")])
def vaso(h):
    old_t="Botellas y vasos térmicos personalizados con tu logo"; new_t="Vasos térmicos y botellas personalizados con tu logo"
    assert h.count(old_t)>=1; h=h.replace(old_t,new_t)
    lis=["Mediterrano Pilates personaliza vasos térmicos (tumblers) de 1,2 L con el logo de tu estudio de pilates, yoga o barre, para que los vendas a tus alumnas.",
         "El logo se aplica a tu estilo, discreto o grande, y el color se ajusta lo más fielmente posible a tu código Pantone.",
         "El vaso térmico suele costar unos 11 € sin IVA y se revende a unos 24 € IVA incluido, es decir, unos 8,83 € de margen por unidad después del IVA (aproximadamente un 45%).",
         "Sin pedido mínimo fijo: preparamos un presupuesto a medida según tu cantidad. Boceto gratis en 24 horas, sin compromiso.",
         "Envío gratis a toda Europa. Mediterrano Pilates es una marca de Ecomtierra Group SL (España) y trabaja con estudios de toda Europa y de fuera de ella."]
    block=('    <div class="en-bref" style="background:#fff;border:1.5px solid var(--line);border-radius:20px;padding:24px 28px;max-width:44em;margin:48px 0 40px">\n'
           '      <p style="font-weight:800;color:var(--green);margin-bottom:10px;letter-spacing:.02em">En resumen</p>\n'
           '      <ul style="margin:0;padding-left:1.1em;line-height:1.6;font-size:.97rem">\n'+"".join(f"        <li>{e(x)}</li>\n" for x in lis)+"      </ul>\n    </div>\n")
    h=before_h2(h,'>Así siempre sales <span class="fx">ganando.</span><',block)
    return add_faq(h,[("¿Qué es un vaso térmico personalizado?","Es un vaso térmico (tumbler) de 1,2 L con el logo de tu estudio, pensado para el uso diario dentro y fuera del estudio. Tus alumnas lo llevan a clase, a la oficina y de viaje."),
                      ("¿Puedo ver el diseño antes de hacer el pedido?","Sí. Recibes un boceto gratis con tu logo en 24 horas y haces el pedido solo después de aprobarlo.")])
run("blog/calcetines-antideslizantes-para-pilates",gids)
run("blog/tote-bag-personalizada-estudio-pilates-yoga",tote)
run("botellas-personalizadas-estudios-pilates",vaso)
