#!/usr/bin/env python3
"""CTR-ronde december 2026 (GSC 10-11 t/m 7-12): titels en descriptions afgestemd op de zoekopdrachten waarvoor
Google de pagina al op positie 7-11 toont. Alleen <title>, meta/og-description, og:title en (ES) een 'En resumen'-blok;
IT krijgt 'calzini' in de eerste 'In breve'-zin. Idempotent."""
import os, re
S = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "site"))
N = " "
C = {
 "calcetines-antideslizantes-personalizados": dict(
   title="Calcetines antideslizantes personalizados para pilates",
   og="Calcetines antideslizantes personalizados para pilates · Mediterrano Pilates",
   desc="Calcetines de pilates personalizados con el logo de tu estudio, tejido o bordado. Desde 50 pares, boceto gratis en 24 h y envío gratis a toda Europa."),
 "fr/chaussettes-antiderapantes-personnalisees": dict(
   title="Chaussettes antidérapantes personnalisées pour le Pilates",
   og="Chaussettes antidérapantes personnalisées pour le Pilates · Mediterrano Pilates",
   desc="Chaussettes antidérapantes personnalisées au logo de votre studio de Pilates, tissé ou brodé. Dès 50 paires, maquette gratuite en 24 h, livraison offerte."),
 "fr/blog/chaussettes-de-pilates-personnalisees": dict(
   title="Chaussettes de Pilates personnalisées : guide pour studios",
   og="Chaussettes de Pilates personnalisées : guide pour studios · Mediterrano Pilates",
   desc="Chaussettes de Pilates personnalisées au logo de votre studio : matière, logo tissé ou brodé, quantité minimale de 50 paires, prix et marge par paire."),
 "fr/gourde-isotherme-personnalisee": dict(
   title="Gourde de Pilates personnalisée à votre logo · 1,2 L",
   og="Gourde de Pilates personnalisée à votre logo · Mediterrano Pilates",
   desc="Gourde isotherme de Pilates de 1,2 L au logo de votre studio, à revendre à vos élèves. Maquette gratuite en 24 h, livraison gratuite en Europe."),
 "it/calze-antiscivolo-personalizzate": dict(
   title="Calze e calzini antiscivolo personalizzati per pilates",
   og="Calze e calzini antiscivolo personalizzati · Mediterrano Pilates",
   desc="Calzini e calze antiscivolo personalizzati con il logo del tuo studio di pilates, intessuto o ricamato. Da 50 paia, mockup gratuito in 24 ore."),
}
for k, v in C.items():
    assert len(v["title"]) <= 60 and len(v["desc"]) <= 155, (k, len(v["title"]), len(v["desc"]))
ES_BLOCK = f'''    <div class="en-bref" style="background:#fff;border:1.5px solid var(--line);border-radius:20px;padding:24px 28px;max-width:44em;margin-bottom:40px">
      <p style="font-weight:800;color:var(--green);margin-bottom:10px;letter-spacing:.02em">En resumen</p>
      <ul style="margin:0;padding-left:1.1em;line-height:1.6;font-size:.97rem">
        <li>Mediterrano Pilates fabrica calcetines antideslizantes personalizados con el logo de tu estudio de pilates, yoga o barre.</li>
        <li>El logo va tejido (jacquard) o bordado, nunca impreso, en el color exacto según tu código Pantone.</li>
        <li>Pedido mínimo: 50 pares, a 6,95{N}€ el par sin IVA. Precio de venta recomendado en España: 14,95–17,95{N}€ con IVA incluido, es decir, unos 5,41–7,88{N}€ de margen por par después del IVA.</li>
        <li>Boceto gratis en 24 horas, sin compromiso. La producción y la entrega tardan unas 4 semanas desde la aprobación del presupuesto y el pago.</li>
        <li>Envío gratis a toda Europa. Mediterrano Pilates es una marca de Ecomtierra Group SL (España) y trabaja con estudios de toda Europa y de fuera de ella.</li>
      </ul>
    </div>
'''
def esc(t): return t.replace("&", "&amp;").replace('"', "&quot;")
for p, v in C.items():
    f = os.path.join(S, p, "index.html"); s = open(f, encoding="utf-8").read(); o = s
    s = re.sub(r"<title>[^<]*</title>", f"<title>{v['title']}</title>", s, 1)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(v["desc"])}">', s, 1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(v["desc"])}">', s, 1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(v["og"])}">', s, 1)
    s = re.sub(r'<meta name="twitter:title" content="[^"]*">', f'<meta name="twitter:title" content="{esc(v["og"])}">', s, 1)
    s = re.sub(r'<meta name="twitter:description" content="[^"]*">', f'<meta name="twitter:description" content="{esc(v["desc"])}">', s, 1)
    if p == "calcetines-antideslizantes-personalizados" and "En resumen</p>" not in s:
        a = '<section class="sheet cream">\n  <div class="wrap" style="padding-top:64px;padding-bottom:8px">\n    <h2>El producto con el que empiezan la mayoría de estudios.</h2>'
        assert s.count(a) == 1
        s = s.replace(a, a.replace("    <h2>", ES_BLOCK + "    <h2>"), 1)
    if p == "it/calze-antiscivolo-personalizzate":
        a = "<li>Mediterrano Pilates produce calze antiscivolo personalizzate con il logo"
        if a in s:
            s = s.replace(a, "<li>Mediterrano Pilates produce calze antiscivolo personalizzate, chiamate anche calzini antiscivolo, con il logo", 1)
    if s != o:
        open(f, "w", encoding="utf-8").write(s); print("bijgewerkt", p)
