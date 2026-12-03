"""Phrase dictionary for the WWII extraction map: {english text: (portuguese, spanish)}.
Written by Claude, not a professional translator; please review (see i18n.py). Anything missing shows in English.
NOT translated on purpose: table titles, variable names, units, source notes and 'underlying source' lines taken from the book;
they are citations of an English-language book."""

UI = {
    "WWII: Who Paid for Germany's War": ("Segunda Guerra: quem pagou a guerra da Alemanha", "Segunda Guerra Mundial: quién pagó la guerra de Alemania"),
    "Show": ("Mostrar", "Mostrar"), "Year": ("Ano", "Año"),
    "What do we have for which country?": ("O que temos de cada país?", "¿Qué tenemos de cada país?"),
    "Zoom: Europe / World": ("Zoom: Europa / Mundo", "Zoom: Europa / Mundo"),
    "Click a country": ("Clique em um país", "Haga clic en un país"),
    "The map colours show the metric chosen above. Blue-grey countries have book data, just not for this metric or year. Grey countries have nothing from the book yet.\nThe panel lists everything extracted for the country, with a footnote on each line.":
        ("As cores do mapa mostram a medida escolhida acima. Países cinza-azulados têm dados do livro, mas não para esta medida ou este ano. Países cinza não têm nada do livro ainda. O painel lista tudo o que foi extraído do país, com uma nota de rodapé em cada linha.",
         "Los colores del mapa muestran la medida elegida arriba. Los países gris azulado tienen datos del libro, pero no para esta medida o este año. Los países grises aún no tienen nada del libro. El panel enumera todo lo extraído del país, con una nota al pie en cada línea."),
    "How to read:": ("Como ler:", "Cómo leer:"),
    " (one value per country, no year)": (" (um valor por país, sem ano)", " (un valor por país, sin año)"),
    "book data exists, but not for this metric/year": ("há dados do livro, mas não para esta medida/ano", "hay datos del libro, pero no para esta medida/año"),
    "n.a.": ("n.d.", "n.d."),
    "in {y}": ("em {y}", "en {y}"),
    "Footnote {n}": ("Nota de rodapé {n}", "Nota al pie {n}"),
    "Book's source note:": ("Nota de fonte do livro:", "Nota de fuente del libro:"),
    "Underlying source:": ("Fonte original:", "Fuente original:"),
    "Transcription confidence:": ("Confiança da transcrição:", "Confianza de la transcripción:"),
    "close": ("fechar", "cerrar"),
    "low": ("baixa", "baja"), "medium": ("média", "media"), "high": ("alta", "alta"), "derived": ("calculado por nós", "calculado por nosotros"),
    "low confidence transcription": ("transcrição de baixa confiança", "transcripción de baja confianza"),
    "medium confidence": ("confiança média", "confianza media"),
    "[computed by us]": ("[calculado por nós]", "[calculado por nosotros]"),
    "[period average]": ("[média do período]", "[media del período]"),
    "Share of occupation costs financed by": ("Parcela dos custos de ocupação financiada por", "Proporción de los costes de ocupación financiada con"),
    "taxes": ("impostos", "impuestos"), "debt": ("dívida", "deuda"), "money creation": ("emissão de moeda", "creación de dinero"),
    "Financing mix: taxes, debt, money creation": ("Composição do financiamento: impostos, dívida, emissão de moeda", "Composición de la financiación: impuestos, deuda, creación de dinero"),
    "The book does not tabulate how {name} financed its occupation costs between taxes, debt and money creation (only France has a year-by-year table). The sections below hold the closest numbers we have (money supply, public debt, bank balances).":
        ("O livro não tabula como {name} financiou seus custos de ocupação entre impostos, dívida e emissão de moeda (só a França tem tabela ano a ano). As seções abaixo contêm os números mais próximos que temos (oferta de moeda, dívida pública, saldos bancários).",
         "El libro no tabula cómo financió {name} sus costes de ocupación entre impuestos, deuda y creación de dinero (solo Francia tiene una tabla año por año). Las secciones de abajo contienen las cifras más cercanas que tenemos (oferta monetaria, deuda pública, saldos bancarios)."),
    "Nothing extracted from the book for this country yet. Chapters cover France, Belgium, the Netherlands, Italy (construction), Norway, Sweden, Denmark, Finland, Czechoslovakia, Bulgaria, the USSR/Ukraine and Poland, plus Germany-wide totals.":
        ("Nada extraído do livro para este país ainda. Os capítulos cobrem França, Bélgica, Países Baixos, Itália (construção), Noruega, Suécia, Dinamarca, Finlândia, Tchecoslováquia, Bulgária, URSS/Ucrânia e Polônia, além de totais para toda a Alemanha.",
         "Todavía no se ha extraído nada del libro para este país. Los capítulos cubren Francia, Bélgica, Países Bajos, Italia (construcción), Noruega, Suecia, Dinamarca, Finlandia, Checoslovaquia, Bulgaria, la URSS/Ucrania y Polonia, además de totales para toda Alemania."),
    "Shown for the book's entity: {name}": ("Exibido para a entidade do livro: {name}", "Mostrado para la entidad del libro: {name}"),
    "{n} series": ("{n} séries", "{n} series"),
    "Totals for all occupied Europe / Germany:": ("Totais para toda a Europa ocupada / Alemanha:", "Totales para toda la Europa ocupada / Alemania:"),
    "Open sovereign debt map": ("Abrir o mapa da dívida soberana", "Abrir el mapa de la deuda soberana"),
    "for this country's debt history": ("para a história da dívida deste país", "para la historia de la deuda de este país"),
    "What we have, by country and theme": ("O que temos, por país e tema", "Lo que tenemos, por país y tema"),
    "(number of distinct series extracted from the book; a dash means none)": ("(número de séries distintas extraídas do livro; um traço significa nenhuma)", "(número de series distintas extraídas del libro; un guion significa ninguna)"),
    "Country": ("País", "País"), "Total": ("Total", "Total"),
    "Table titles, notes and source notes below are quoted from the book in English.": ("Os títulos de tabelas, notas e notas de fonte abaixo são citados do livro, em inglês.", "Los títulos de tablas, notas y notas de fuente de abajo se citan del libro, en inglés."),
    "Play": ("Reproduzir", "Reproducir"), "Pause": ("Pausar", "Pausar"),
    "Search a country": ("Buscar um país", "Buscar un país"),
    "Download CSV": ("Baixar CSV", "Descargar CSV"),
    " to ": (" a ", " a "),
    "in the book": ("no livro", "en el libro"),
    "Czechoslovakia in the book": ("Tchecoslováquia no livro", "Checoslovaquia en el libro"),
    "USSR in the book": ("URSS no livro", "URSS en el libro"),
}

SECTIONS = {
    "Occupation costs and extraction": ("Custos de ocupação e extração", "Costes de ocupación y extracción"),
    "Financing: taxes, debt, money": ("Financiamento: impostos, dívida, moeda", "Financiación: impuestos, deuda, dinero"),
    "Clearing, trade and payments": ("Compensação (clearing), comércio e pagamentos", "Compensación (clearing), comercio y pagos"),
    "Forced labor, POWs and people": ("Trabalho forçado, prisioneiros de guerra e pessoas", "Trabajo forzoso, prisioneros de guerra y personas"),
    "Economy, prices and output": ("Economia, preços e produção", "Economía, precios y producción"),
    "Other": ("Outros", "Otros"),
}

METRIC = {
    "Occupation costs, % of GDP (strict: only countries where the book gives costs and GDP)":
        ("Custos de ocupação, % do PIB (estrito: só países em que o livro traz custos e PIB)", "Costes de ocupación, % del PIB (estricto: solo países en los que el libro da costes y PIB)"),
    "Payments to Germany, % of GDP (broad: bases differ by country, see hover)":
        ("Pagamentos à Alemanha, % do PIB (amplo: as bases diferem por país, veja o texto ao passar o mouse)", "Pagos a Alemania, % del PIB (amplio: las bases difieren según el país, véase el texto emergente)"),
    "Share of occupation costs paid for by money creation": ("Parcela dos custos de ocupação paga com emissão de moeda", "Proporción de los costes de ocupación pagada con creación de dinero"),
    "Forced labor in Germany: civilian deportees + POWs, % of prewar labor force":
        ("Trabalho forçado na Alemanha: civis deportados + prisioneiros de guerra, % da força de trabalho pré-guerra", "Trabajo forzoso en Alemania: civiles deportados + prisioneros de guerra, % de la fuerza laboral de antes de la guerra"),
    "Peak POW employment in Germany, % of prewar labor force": ("Pico de emprego de prisioneiros de guerra na Alemanha, % da força de trabalho pré-guerra", "Máximo de empleo de prisioneros de guerra en Alemania, % de la fuerza laboral de antes de la guerra"),
    "Data coverage: how many book series we hold per country": ("Cobertura de dados: quantas séries do livro temos por país", "Cobertura de datos: cuántas series del libro tenemos por país"),
    "% of GDP": ("% do PIB", "% del PIB"),
    "% of occupation costs": ("% dos custos de ocupação", "% de los costes de ocupación"),
    "% of prewar labor force": ("% da força de trabalho pré-guerra", "% de la fuerza laboral de antes de la guerra"),
    "series": ("séries", "series"),
    "France: printed by White. Norway: computed by us (German withdrawals on the occupation account / Vogt GDP).":
        ("França: impresso por White. Noruega: calculado por nós (saques alemães na conta de ocupação / PIB de Vogt).", "Francia: impreso por White. Noruega: calculado por nosotros (retiradas alemanas de la cuenta de ocupación / PIB de Vogt)."),
    "Mixed bases: France and Norway occupation costs; Belgium occupation PLUS clearing; Netherlands all real payments (1940 and 1943 only); Denmark 1940-45 average.":
        ("Bases mistas: custos de ocupação da França e da Noruega; Bélgica, ocupação MAIS clearing; Países Baixos, todos os pagamentos reais (só 1940 e 1943); Dinamarca, média de 1940-45.",
         "Bases mixtas: costes de ocupación de Francia y Noruega; Bélgica, ocupación MÁS clearing; Países Bajos, todos los pagos reales (solo 1940 y 1943); Dinamarca, media de 1940-45."),
    "France only (White, Table 2). The other countries' financing mixes are not tabulated in the book.":
        ("Somente França (White, Tabela 2). As composições de financiamento dos outros países não são tabuladas no livro.", "Solo Francia (White, Cuadro 2). El libro no tabula la composición de la financiación de los demás países."),
    "Custodis, Table 10 (aggregate 1942-44). France, Belgium, Netherlands only.": ("Custodis, Tabela 10 (agregado 1942-44). Somente França, Bélgica e Países Baixos.", "Custodis, Cuadro 10 (agregado 1942-44). Solo Francia, Bélgica y Países Bajos."),
    "Custodis, Table 13.": ("Custodis, Tabela 13.", "Custodis, Cuadro 13."),
    "Counts every extracted variable. Shows where the book is rich (Bulgaria, Sweden, Finland) and thin.":
        ("Conta cada variável extraída. Mostra onde o livro é rico (Bulgária, Suécia, Finlândia) e onde é escasso.", "Cuenta cada variable extraída. Muestra dónde el libro es rico (Bulgaria, Suecia, Finlandia) y dónde es escaso."),
}

BASIS = {
    "Share of French occupation costs financed by debt": ("Parcela dos custos de ocupação franceses financiada com dívida", "Proporción de los costes de ocupación franceses financiada con deuda"),
    "Share of French occupation costs financed by money creation": ("Parcela dos custos de ocupação franceses financiada com emissão de moeda", "Proporción de los costes de ocupación franceses financiada con creación de dinero"),
    "Share of French occupation costs financed by taxes": ("Parcela dos custos de ocupação franceses financiada com impostos", "Proporción de los costes de ocupación franceses financiada con impuestos"),
    "Aggregate civilian deportees plus POWs in Germany, 1942-44 (Custodis Table 10)": ("Total de civis deportados mais prisioneiros de guerra na Alemanha, 1942-44 (Custodis, Tabela 10)", "Total de civiles deportados más prisioneros de guerra en Alemania, 1942-44 (Custodis, Cuadro 10)"),
    "German withdrawals on the occupation account / GDP (Vogt estimate)": ("Saques alemães na conta de ocupação / PIB (estimativa de Vogt)", "Retiradas alemanas de la cuenta de ocupación / PIB (estimación de Vogt)"),
    "Occupation costs paid to Germany / French GDP (as printed)": ("Custos de ocupação pagos à Alemanha / PIB francês (como impresso)", "Costes de ocupación pagados a Alemania / PIB francés (tal como se imprimió)"),
    "All real payments to Germans, 1938 prices; only 1940 and 1943 printed": ("Todos os pagamentos reais a alemães, preços de 1938; só 1940 e 1943 impressos", "Todos los pagos reales a alemanes, precios de 1938; solo se imprimieron 1940 y 1943"),
    "Material costs of war, 1940-45 AVERAGE shown for every year": ("Custos materiais da guerra, MÉDIA de 1940-45 mostrada em todos os anos", "Costes materiales de la guerra, MEDIA de 1940-45 mostrada para todos los años"),
    "Occupation costs only": ("Somente custos de ocupação", "Solo costes de ocupación"),
    "Occupation payments PLUS clearing debt (Belgian GDP, as printed)": ("Pagamentos de ocupação MAIS dívida de clearing (PIB belga, como impresso)", "Pagos de ocupación MÁS deuda de clearing (PIB belga, tal como se imprimió)"),
    "Peak POW employment in Germany / prewar domestic labor force (Custodis Table 13)": ("Pico de emprego de prisioneiros de guerra na Alemanha / força de trabalho doméstica pré-guerra (Custodis, Tabela 13)", "Máximo de empleo de prisioneros de guerra en Alemania / fuerza laboral nacional de antes de la guerra (Custodis, Cuadro 13)"),
}

ALL = {}
for _d in (UI, SECTIONS, METRIC, BASIS):
    ALL.update(_d)
