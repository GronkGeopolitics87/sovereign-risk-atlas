"""i18n_wars.py - Portuguese and Spanish phrases for the wars tab (wars_map.py).
Format {english: (portuguese, spanish)}.  English is the key; a missing phrase simply shows in English.
Written by Claude, not a professional translator: review them (phrases marked # REVIEW are the least certain).
Text that comes from the data (descriptions of transcribed figures, table titles, source notes, licences) stays in English: it is a citation."""

UI = {
    "War": ("Guerra", "Guerra"),
    "Show": ("Mostrar", "Mostrar"),
    "Zoom: Europe / World": ("Zoom: Europa / Mundo", "Zoom: Europa / Mundo"),
    "Search a country": ("Buscar um país", "Buscar un país"),
    "Download CSV": ("Baixar CSV", "Descargar CSV"),
    "Copy link": ("Copiar link", "Copiar enlace"),
    "Copied": ("Copiado", "Copiado"),
    "Wars: Who Could Afford Them": ("Guerras: quem podia pagá-las", "Guerras: quién podía permitírselas"),
    " to ": (" a ", " a "),
    "n.a.": ("n.d.", "n.d."),
    "close": ("fechar", "cerrar"),
    "Source": ("Fonte", "Fuente"),
    "Accessed": ("Acesso em", "Consultado el"),
    "License:": ("Licença:", "Licencia:"),
    "page": ("página", "página"),
    "Dates:": ("Datas:", "Fechas:"),
    "Click a country": ("Clique em um país", "Haz clic en un país"),
    "The map shows the metric chosen above. Blue-grey countries have data for this war but not for this metric. Charts and figures appear here when you click a country.":
        ("O mapa mostra a métrica escolhida acima. Países azul-acinzentados têm dados desta guerra, mas não desta métrica. Gráficos e cifras aparecem aqui ao clicar em um país.",
         "El mapa muestra la métrica elegida arriba. Los países gris azulado tienen datos de esta guerra, pero no de esta métrica. Los gráficos y las cifras aparecen aquí al hacer clic en un país."),
    "Descriptions of transcribed figures, table titles and source notes are kept in English: they are citations.":
        ("As descrições das cifras transcritas, os títulos das tabelas e as notas das fontes ficam em inglês: são citações.",
         "Las descripciones de las cifras transcritas, los títulos de las tablas y las notas de las fuentes se mantienen en inglés: son citas."),
    "data exists for this war, but not for this metric": ("há dados desta guerra, mas não desta métrica", "hay datos de esta guerra, pero no de esta métrica"),
    "Open sovereign debt map": ("Abrir o mapa da dívida soberana", "Abrir el mapa de deuda soberana"),
    "Open scorecard": ("Abrir o scorecard de risco", "Abrir el scorecard de riesgo"),
    "Ranking": ("Ranking", "Ranking"),
    "Time series": ("Séries temporais", "Series temporales"),
    "Fiscal state at fixed points": ("Situação fiscal em pontos fixos", "Situación fiscal en puntos fijos"),
    "How the war was paid for: transcribed figures": ("Como a guerra foi paga: cifras transcritas", "Cómo se pagó la guerra: cifras transcritas"),
    "War-wide totals": ("Totais da guerra", "Totales de la guerra"),
    "Public debt / GDP: belligerents against neutrals": ("Dívida pública / PIB: beligerantes e neutros", "Deuda pública / PIB: beligerantes frente a neutrales"),
    "Nothing in the database for {name} in this war yet.": ("Ainda não há nada na base de dados sobre {name} nesta guerra.", "Todavía no hay nada en la base de datos sobre {name} en esta guerra."),
    "No JST fiscal series for this country in this war (JST covers 18 countries).":
        ("Sem séries fiscais do JST para este país nesta guerra (o JST cobre 18 países).", "Sin series fiscales del JST para este país en esta guerra (el JST cubre 18 países)."),
    "No JST series for this country.": ("Sem séries do JST para este país.", "Sin series del JST para este país."),
    "No financing figures transcribed for this country in this war yet.":
        ("Ainda não há cifras de financiamento transcritas para este país nesta guerra.", "Todavía no hay cifras de financiación transcritas para este país en esta guerra."),
    "entered {y}": ("entrou em {y}", "entró en {y}"),
    "year before": ("ano anterior", "año previo"), "onset": ("início", "inicio"), "peak": ("pico", "máximo"), "end": ("fim", "final"), "end + 5": ("fim + 5", "final + 5"),
    "peak in": ("pico em", "máximo en"),
    "{n} figures": ("{n} cifras", "{n} cifras"), "1 figure": ("1 cifra", "1 cifra"),
    "{n} figures here are contradicted by another source; both are shown.":
        ("{n} cifras aqui são contrariadas por outra fonte; ambas são mostradas.", "{n} cifras de aquí son contradichas por otra fuente; se muestran ambas."),
    "Sources disagree on this figure": ("As fontes divergem sobre este número", "Las fuentes discrepan sobre esta cifra"),
    "derived": ("derivado", "derivado"),
    "checked against the page": ("conferido com a página", "comprobado con la página"),
    "not yet checked against the page": ("ainda não conferido com a página", "aún no comprobado con la página"),
    "low": ("baixa", "baja"),
    "JST gives": ("JST indica", "JST indica"),
    "at least": ("pelo menos", "al menos"), "at most": ("no máximo", "como máximo"),
    "median, belligerents": ("mediana, beligerantes", "mediana, beligerantes"), "median, neutrals": ("mediana, neutros", "mediana, neutrales"),
    "war years": ("anos de guerra", "años de guerra"),
    "Public debt / GDP, median of countries with data (JST)": ("Dívida pública / PIB, mediana dos países com dados (JST)", "Deuda pública / PIB, mediana de los países con datos (JST)"),
    "Public debt / GDP (%)": ("Dívida pública / PIB (%)", "Deuda pública / PIB (%)"),
    "Government spending / GDP (%)": ("Gasto público / PIB (%)", "Gasto público / PIB (%)"),
    "CPI inflation (% a year)": ("Inflação (IPC, % ao ano)", "Inflación (IPC, % anual)"),
    "Public debt / GDP": ("Dívida pública / PIB", "Deuda pública / PIB"),
    "Revenue / GDP": ("Receita / PIB", "Ingresos / PIB"),
    "Spending / GDP": ("Gasto / PIB", "Gasto / PIB"),
    "Balance (revenue - spending)": ("Saldo (receita - gasto)", "Saldo (ingresos - gasto)"),
    "CPI inflation": ("Inflação (IPC)", "Inflación (IPC)"),
    "Long-term bond yield": ("Rendimento dos títulos de longo prazo", "Rendimiento de los bonos a largo plazo"),
}

UNITS = {
    "% of GDP": ("% do PIB", "% del PIB"), "% a year": ("% ao ano", "% anual"),
    "percentage points": ("pontos percentuais", "puntos porcentuales"), "US dollars": ("dólares americanos", "dólares estadounidenses"),
}

METRICS = {
    "Role in the war": ("Papel na guerra", "Papel en la guerra"),
    "Public debt / GDP in the year before the war": ("Dívida pública / PIB no ano anterior à guerra", "Deuda pública / PIB en el año previo a la guerra"),
    "Change in debt / GDP, year before the war to its end": ("Variação da dívida / PIB, do ano anterior à guerra até o fim dela", "Variación de la deuda / PIB, del año previo a la guerra hasta su final"),
    "Change in debt / GDP, year before the war to five years after": ("Variação da dívida / PIB, do ano anterior à guerra até cinco anos depois", "Variación de la deuda / PIB, del año previo a la guerra a cinco años después"),
    "Peak government spending / GDP during the war": ("Pico do gasto público / PIB durante a guerra", "Máximo del gasto público / PIB durante la guerra"),
    "Peak inflation, war onset to five years after": ("Pico de inflação, do início da guerra até cinco anos depois", "Máximo de inflación, del inicio de la guerra a cinco años después"),
    "Fiscal balance in the year before the war (revenue minus spending)": ("Saldo fiscal no ano anterior à guerra (receita menos gasto)", "Saldo fiscal en el año previo a la guerra (ingresos menos gasto)"),
    "Net direct war cost per head (Bogart 1920)": ("Custo direto líquido da guerra por habitante (Bogart 1920)", "Coste directo neto de la guerra por habitante (Bogart 1920)"),
    "Who fought, who was occupied, who stayed neutral. Project coding from standard histories; to be checked against the Correlates of War file.":
        ("Quem lutou, quem foi ocupado, quem ficou neutro. Classificação do projeto a partir de histórias de referência; a verificar com o arquivo Correlates of War.",
         "Quién combatió, quién fue ocupado, quién se mantuvo neutral. Clasificación del proyecto a partir de historias de referencia; pendiente de verificar con el archivo Correlates of War."),
    "Jorda-Schularick-Taylor (JST) series. Only the 18 JST countries are covered.": ("Série de Jordà-Schularick-Taylor (JST). Cobre apenas os 18 países do JST.", "Serie de Jordà-Schularick-Taylor (JST). Solo cubre los 18 países del JST."),
    "End-of-war debt minus pre-war debt. Blank where JST lacks either year (Germany and France have gaps around 1918).":
        ("Dívida no fim da guerra menos dívida antes da guerra. Em branco onde o JST não tem um dos anos (Alemanha e França têm lacunas em torno de 1918).",
         "Deuda al final de la guerra menos deuda previa a la guerra. En blanco donde el JST no tiene uno de los dos años (Alemania y Francia tienen lagunas en torno a 1918)."),
    "Shows the bill that arrived after the fighting: reconstruction, interest, late payments.":
        ("Mostra a conta que chegou depois dos combates: reconstrução, juros, pagamentos atrasados.", "Muestra la factura que llegó después de los combates: reconstrucción, intereses, pagos tardíos."),
    "Highest value in the war years. 1914 single-year values mix fiscal and calendar years, so treat them as rough.":
        ("Maior valor nos anos de guerra. Valores de um único ano em 1914 misturam ano fiscal e ano civil; trate-os como aproximados.",
         "Valor más alto en los años de guerra. Los valores de un solo año en 1914 mezclan año fiscal y año natural; trátalos como aproximados."),
    "Highest annual CPI inflation from the onset to five years after the end. Finland 1918 (241%) and Japan 1945 (976%) exceed the scale.":
        ("Maior inflação anual (IPC) do início da guerra até cinco anos após o fim. Finlândia 1918 (241%) e Japão 1945 (976%) ultrapassam a escala.",
         "Mayor inflación anual (IPC) desde el inicio hasta cinco años después del final. Finlandia 1918 (241%) y Japón 1945 (976%) superan la escala."),
    "Negative = deficit. Calculated by this project from two JST series.": ("Negativo = déficit. Calculado por este projeto a partir de duas séries do JST.", "Negativo = déficit. Calculado por este proyecto a partir de dos series del JST."),
    "Bogart's direct costs net of inter-allied transfers, from Broadberry and Harrison 2005, Table 6. Entities as in the source (Austria-Hungary, Turkey and Bulgaria).":
        ("Custos diretos de Bogart, líquidos de transferências entre aliados, de Broadberry e Harrison 2005, Tabela 6. Entidades como na fonte (Áustria-Hungria, Turquia e Bulgária).",
         "Costes directos de Bogart, netos de transferencias entre aliados, de Broadberry y Harrison 2005, Cuadro 6. Entidades como en la fuente (Austria-Hungría, Turquía y Bulgaria)."),
}

DATA_WORDS = {   # words that come from the data tables (war names, roles, sides, themes)
    "Russo-Japanese War": ("Guerra Russo-Japonesa", "Guerra Ruso-Japonesa"), "First World War": ("Primeira Guerra Mundial", "Primera Guerra Mundial"),
    "Spanish Civil War": ("Guerra Civil Espanhola", "Guerra Civil Española"), "Second World War (Europe and Pacific)": ("Segunda Guerra Mundial (Europa e Pacífico)", "Segunda Guerra Mundial (Europa y Pacífico)"),
    "Korean War": ("Guerra da Coreia", "Guerra de Corea"),
    "interstate": ("interestatal", "interestatal"), "interstate (world war)": ("interestatal (guerra mundial)", "interestatal (guerra mundial)"),
    "civil war with foreign intervention": ("guerra civil com intervenção estrangeira", "guerra civil con intervención extranjera"),
    "Belligerent": ("Beligerante", "Beligerante"), "Occupied": ("Ocupado", "Ocupado"), "Intervener": ("Interventor", "Interventor"),
    "Part of a belligerent": ("Parte de um beligerante", "Parte de un beligerante"), "Neutral": ("Neutro", "Neutral"),
    "Allied": ("Aliado", "Aliado"), "Central": ("Potências Centrais", "Potencias Centrales"), "Axis": ("Eixo", "Eje"), "Axis co-belligerent": ("Cobeligerante do Eixo", "Cobeligerante del Eje"),
    "both sides": ("ambos os lados", "ambos bandos"), "Nationalist side": ("lado nacionalista", "bando nacionalista"), "UN Command": ("Comando da ONU", "Mando de la ONU"),
    "Republic": ("República", "República"), "Nationalist": ("Nacionalista", "Nacionalista"),
    "Russian Empire in the source": ("Império Russo na fonte", "Imperio ruso en la fuente"), "Austria-Hungary in the source": ("Áustria-Hungria na fonte", "Austria-Hungría en la fuente"),
    "Turkey and Bulgaria in the source": ("Turquia e Bulgária na fonte", "Turquía y Bulgaria en la fuente"),
    "War spending and costs": ("Gasto e custos de guerra", "Gasto y costes de guerra"), "Taxes, borrowing and loans": ("Impostos, endividamento e empréstimos", "Impuestos, endeudamiento y préstamos"),
    "Money creation": ("Emissão de moeda", "Emisión de dinero"), "Gold, silver and foreign credit": ("Ouro, prata e crédito externo", "Oro, plata y crédito exterior"),
    "Reparations": ("Reparações", "Reparaciones"), "Resources and prices": ("Recursos e preços", "Recursos y precios"), "Other": ("Outros", "Otros"),
}

ALL = {}
for _d in (UI, UNITS, METRICS, DATA_WORDS):
    ALL.update(_d)
