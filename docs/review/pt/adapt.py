#!/usr/bin/env python3
"""Stap 1 voor /pt/: maakt van de Italiaanse segmenten (segs/) een Italiaanse brontekst over Portugal (src/),
klaar voor DeepL IT -> PT-PT. Cijfers volgen de Portugese btw (23%); zie MARGES.md.
Segmenten die inhoudelijk anders zijn voor Portugal (btw, zorgregels, juridisch) krijgen een Portugese tekst
uit OVERRIDES en worden niet vertaald (regel '@@OVR n@@' in src/)."""
import os, re, json
HERE = os.path.dirname(os.path.abspath(__file__))

NUM = [  # Italiaans (22%) -> Portugees (23%); inkoop en adviesprijzen blijven gelijk
    ("5,30–7,76", "5,20–7,64"), ("43–53%", "43–52%"), ("265–388", "260–382"),
    ("7,76 €", "7,64 €"), ("7,76 euro", "7,64 euro"), ("(53%)", "(52%)"), ("53 per cento", "52 per cento"),
    ("8,67", "8,51"), ("4,80–8,90", "4,70–8,77"),
    ("circa 8,50 €", "circa 8,33 €"), ("circa 9,50 €", "circa 9,33 €"), ("circa 10,00 €", "circa 9,83 €"),
    ("3,24 €", "3,36 €"), ("14,71 €", "14,59 €"), ("161,84 €", "167,83 €"), ("735,66 €", "729,67 €"), ("388,16 €", "382,17 €"),
    ("310 €", "306 €"), ("3.725 €", "3667 €"),
    ("≈8,50 € (42%)", "≈8,33 € (41%)"),
    ("22%", "23%"), ("22 %", "23 %"),
]
TXT = [
    ("Italia e Svizzera comprese", "Portogallo compreso"), ("Italia compresa", "Portogallo compreso"),
    ("in Italia e in Svizzera", "in Portogallo"), ("l'IVA italiana", "l'IVA portoghese"), ("studio italiano", "studio portoghese"),
    ("esempio, Italia,", "esempio, Portogallo,"), ("Italia · Milano", "Portogallo · Lisbona"),
    ("in Italia, in Svizzera e nel resto d'Europa", "in Portogallo, nel resto d'Europa e anche fuori dall'Europa"),
    ("Esempio di margine per l'Italia", "Esempio di margine per il Portogallo"),
    ("nel Regno Unito o in Norvegia", "nel Regno Unito o in Brasile"),
    ("in Italia", "in Portogallo"),
]

OVR = {
 # btw-uitleg (FAQ en prijzenpagina)
 "Mediterrano Pilates fattura dalla Spagna. Se il tuo studio ha una partita IVA attiva nel VIES":
 "A Mediterrano Pilates fatura a partir de Espanha. Se o seu estúdio tem um número de IVA válido no VIES, a fatura é emitida sem IVA, como transmissão intracomunitária de bens, e o IVA é autoliquidado por si em Portugal (inversão do sujeito passivo, reverse charge). Sem um número de IVA válido no VIES, por exemplo no caso de uma associação ou de um profissional isento ao abrigo do artigo 53.º do Código do IVA, a fatura inclui IVA: normalmente o espanhol, ou o português quando as regras europeias das vendas à distância o preveem. Indicamos o tratamento exato no orçamento; nos casos particulares, confirme com o seu contabilista certificado. Para envios para fora da União Europeia, por exemplo para a Suíça, o Reino Unido ou o Brasil, a fatura é emitida sem IVA: os impostos de importação, eventuais direitos aduaneiros e as despesas de desalfandegamento ficam sempre a cargo do destinatário.",
 "Come funziona l'IVA per uno studio italiano?": "Como funciona o IVA para um estúdio em Portugal?",
 # fisio
 "In Italia la comunicazione di un professionista sanitario":
 "Em Portugal, a comunicação de um profissional de saúde rege-se pelo código deontológico da sua profissão e, no que toca à publicidade em saúde, pelo Decreto-Lei n.º 238/2015, cuja aplicação é fiscalizada pela Entidade Reguladora da Saúde (ERS). No caso dos fisioterapeutas, o cumprimento do código deontológico é acompanhado pela Ordem dos Fisioterapeutas. Estas regras servem sobretudo para evitar que se atribuam a um produto efeitos na saúde sem fundamento e que se tente atrair ou fidelizar o paciente com ofertas.",
 "Per quanto ne sappiamo e in termini generali, vendere una calza antiscivolo":
 "Tanto quanto sabemos e em termos gerais, vender meias antiderrapantes, um copo térmico ou uma tote bag com o logótipo da clínica não se enquadraria neste âmbito: seria a venda de um produto de uso corrente, como num estúdio de pilates ou numa loja. Não é publicidade a um tratamento nem uma oferta associada à consulta. Ainda assim, confirme com a sua Ordem profissional, que pode precisar esta leitura em função da sua situação, e com o seu contabilista certificado: a venda de produtos é uma atividade comercial distinta da prestação de cuidados de saúde e está sujeita a IVA à taxa de 23%.",
 "È una nostra interpretazione, rivista a novembre 2026":
 "É a nossa interpretação, revista em novembro de 2026; a legislação pode mudar e varia de país para país: em Portugal e em Espanha, a comunicação dos profissionais de saúde tem regras próprias. Antes de comunicar a venda, confirme com a sua Ordem ou associação profissional que esta abordagem é compatível com o código deontológico. Mais pormenores na nossa",
 # juridisch
 "Informazioni fornite ai sensi dell'articolo 10 della legge spagnola 34/2002":
 "Informação prestada nos termos do artigo 10.º da lei espanhola 34/2002 (LSSI-CE), que transpõe a Diretiva 2000/31/CE sobre o comércio eletrónico (transposta em Portugal pelo Decreto-Lei n.º 7/2004)",
 "Mediterrano Pilates è un marchio di Ecomtierra Group SL. Lavoriamo dalla Spagna e forniamo prodotti personalizzati a clienti professionali":
 "A Mediterrano Pilates é uma marca da Ecomtierra Group SL. Trabalhamos a partir de Espanha e fornecemos produtos personalizados a clientes profissionais (estúdios de pilates, yoga e barre e clínicas de fisioterapia) em Portugal, no resto da Europa e fora dela.",
 "Se ritieni che i tuoi diritti non siano rispettati, puoi proporre reclamo":
 "Se considerar que os seus direitos não estão a ser respeitados, pode apresentar reclamação à autoridade de controlo que preferir, em especial à Agencia Española de Protección de Datos (AEPD, aepd.es), competente para a Ecomtierra Group SL, ou à autoridade do seu país: em Portugal, a Comissão Nacional de Proteção de Dados (CNPD, cnpd.pt).",
 "Ai sensi dell'articolo 122 del Codice in materia di protezione dei dati personali":
 "Nos termos do artigo 5.º da Lei n.º 41/2004, de 18 de agosto, na redação dada pela Lei n.º 46/2012, e do Regulamento Geral sobre a Proteção de Dados (RGPD)",
 "Le presenti condizioni sono disponibili in italiano":
 "Estas condições estão disponíveis em português, espanhol, inglês, alemão, neerlandês, francês e italiano. Em caso de divergência, prevalece a versão espanhola.",
}

def adapt(line):
    for k, v in OVR.items():
        body = line[3:] if line.startswith("LD ") else line
        if body.startswith(k):
            return None, v
    out = line
    for a, b in NUM + TXT:
        out = out.replace(a, b)
    return out, None

if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "src"), exist_ok=True)
    ovr_map, n_ovr, n_chg = {}, 0, 0
    for f in sorted(os.listdir(os.path.join(HERE, "segs"))):
        lines = open(os.path.join(HERE, "segs", f), encoding="utf-8").read().rstrip("\n").split("\n")
        out = []
        for i, l in enumerate(lines):
            a, o = adapt(l)
            if o is not None:
                key = f"{f[:-4]}:{i+1}"; ovr_map[key] = ("LD " if l.startswith("LD ") else "") + o
                out.append(f"@@OVR {key}@@"); n_ovr += 1
            else:
                out.append(a); n_chg += a != l
        open(os.path.join(HERE, "src", f), "w", encoding="utf-8").write("\n".join(out) + "\n")
    json.dump(ovr_map, open(os.path.join(HERE, "overrides.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("overrides", n_ovr, "aangepast", n_chg)
    rest = []
    for f in sorted(os.listdir(os.path.join(HERE, "src"))):
        for i, l in enumerate(open(os.path.join(HERE, "src", f), encoding="utf-8")):
            if re.search(r"Itali|Svizzer|Milano|commercialist|Garante|\b22\s?%|7,76|5,30|8,67", l):
                rest.append(f"{f}:{i+1}: {l[:160].rstrip()}")
    print("\n".join(rest))
