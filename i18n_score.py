"""i18n_score.py - Portuguese and Spanish phrases for the scorecard tab (scorecard_map.py).
Format {english: (portuguese, spanish)}. English is the key; a missing phrase simply shows in English.
Written by Claude, not a professional translator: please review. Text from the data (citations, licences) stays in English."""

ALL = {
    # controls
    "Show": ("Mostrar", "Mostrar"), "Year": ("Ano", "Año"), "Play": ("Reproduzir", "Reproducir"), "Pause": ("Pausar", "Pausar"),
    "Search a country": ("Buscar um país", "Buscar un país"), "Download CSV": ("Baixar CSV", "Descargar CSV"),
    "Copy link": ("Copiar link", "Copiar enlace"), "Copied": ("Copiado", "Copiado"),
    "Composite score": ("Pontuação composta", "Puntuación compuesta"), "Country-Risk Scorecard": ("Painel de risco-país", "Panel de riesgo país"),
    "percentile": ("percentil", "percentil"), "Percentile": ("Percentil", "Percentil"), "Score": ("Pontuação", "Puntuación"),
    "n.a.": ("n.d.", "n.d."), "close": ("fechar", "cerrar"), "Source": ("Fonte", "Fuente"), "Accessed": ("Acesso em", "Consultado el"),
    "License:": ("Licença:", "Licencia:"), "100 = most vulnerable": ("100 = mais vulnerável", "100 = más vulnerable"),
    # groups
    "Fiscal": ("Fiscal", "Fiscal"), "External": ("Externo", "Externo"), "Prices and credit": ("Preços e crédito", "Precios y crédito"),
    # components
    "Government gross debt / GDP": ("Dívida bruta do governo / PIB", "Deuda bruta del gobierno / PIB"),
    "Net interest / government revenue": ("Juros líquidos / receita do governo", "Intereses netos / ingresos del gobierno"),
    "Primary balance / GDP (negative = deficit)": ("Resultado primário / PIB (negativo = déficit)", "Saldo primario / PIB (negativo = déficit)"),
    "Current account / GDP (negative = deficit)": ("Conta corrente / PIB (negativo = déficit)", "Cuenta corriente / PIB (negativo = déficit)"),
    "Reserves / GDP": ("Reservas / PIB", "Reservas / PIB"),
    "Reserves / total external debt": ("Reservas / dívida externa total", "Reservas / deuda externa total"),
    "External debt / GNI": ("Dívida externa / RNB", "Deuda externa / RNB"),
    "Short-term share of external debt": ("Parcela de curto prazo da dívida externa", "Proporción a corto plazo de la deuda externa"),
    "Inflation (average CPI)": ("Inflação (IPC médio)", "Inflación (IPC medio)"),
    "Private debt (loans and securities) / GDP": ("Dívida privada (empréstimos e títulos) / PIB", "Deuda privada (préstamos y valores) / PIB"),
    # units
    "% of GDP": ("% do PIB", "% del PIB"), "% of revenue": ("% da receita", "% de los ingresos"), "% of external debt": ("% da dívida externa", "% de la deuda externa"),
    "% of GNI": ("% da RNB", "% del RNB"), "% a year": ("% ao ano", "% al año"),
    # sidebar
    "Weights": ("Pesos", "Pesos"), "Equal": ("Iguais", "Iguales"), "Fiscal focus": ("Foco fiscal", "Enfoque fiscal"),
    "External focus": ("Foco externo", "Enfoque externo"), "Prices and credit focus": ("Foco em preços e crédito", "Enfoque en precios y crédito"),
    "{n} countries": ("{n} países", "{n} países"), "Minimum indicators needed": ("Mínimo de indicadores exigido", "Mínimo de indicadores exigido"),
    "A country is scored only if it has at least this many indicators with weight above zero.":
        ("Um país só é pontuado se tiver pelo menos este número de indicadores com peso acima de zero.",
         "Un país solo recibe puntuación si tiene al menos este número de indicadores con peso superior a cero."),
    # map and panel
    "rank {r} of {n}": ("posição {r} de {n}", "puesto {r} de {n}"), "{k} of {m} indicators used": ("{k} de {m} indicadores usados", "{k} de {m} indicadores usados"),
    "not enough data: {k} of {m} indicators": ("dados insuficientes: {k} de {m} indicadores", "datos insuficientes: {k} de {m} indicadores"),
    "Each indicator is ranked 0-100 against all countries with data that year (100 = more vulnerable than every other); the score is the weighted average of the available ranks. A relative ranking, not a probability of default.":
        ("Cada indicador é classificado de 0 a 100 frente a todos os países com dados naquele ano (100 = mais vulnerável que todos os outros); a pontuação é a média ponderada das posições disponíveis. É um ranking relativo, não uma probabilidade de calote.",
         "Cada indicador se clasifica de 0 a 100 frente a todos los países con datos ese año (100 = más vulnerable que todos los demás); la puntuación es el promedio ponderado de las posiciones disponibles. Es un ranking relativo, no una probabilidad de impago."),
    "top fifth (most vulnerable)": ("quinto superior (mais vulnerável)", "quinto superior (más vulnerable)"), "second fifth": ("segundo quinto", "segundo quinto"),
    "middle fifth": ("quinto do meio", "quinto central"), "fourth fifth": ("quarto quinto", "cuarto quinto"),
    "bottom fifth (least vulnerable)": ("quinto inferior (menos vulnerável)", "quinto inferior (menos vulnerable)"),
    "No indicators for {name} in {y}.": ("Sem indicadores para {name} em {y}.", "Sin indicadores para {name} en {y}."),
    "{k} of {m} indicators used in {y}": ("{k} de {m} indicadores usados em {y}", "{k} de {m} indicadores usados en {y}"),
    "Not scored in {y}: only {k} of the {m} indicators are available with weight above zero (minimum {min}).":
        ("Sem pontuação em {y}: apenas {k} dos {m} indicadores estão disponíveis com peso acima de zero (mínimo {min}).",
         "Sin puntuación en {y}: solo {k} de los {m} indicadores están disponibles con peso superior a cero (mínimo {min})."),
    "By group": ("Por grupo", "Por grupo"), "Indicators": ("Indicadores", "Indicadores"), "value": ("valor", "valor"), "weight": ("peso", "peso"),
    "Score over time (current weights)": ("Pontuação ao longo do tempo (pesos atuais)", "Puntuación a lo largo del tiempo (pesos actuales)"),
    "Open sovereign debt map": ("Abrir mapa da dívida soberana", "Abrir mapa de deuda soberana"), "Open wars map": ("Abrir mapa das guerras", "Abrir mapa de las guerras"),
    # home
    "{n} countries scored in {y}. Move the weights on the left and watch the map and ranking change; click a country for its breakdown.":
        ("{n} países pontuados em {y}. Mexa nos pesos à esquerda e veja o mapa e o ranking mudarem; clique em um país para ver o detalhe.",
         "{n} países con puntuación en {y}. Mueve los pesos a la izquierda y mira cómo cambian el mapa y el ranking; haz clic en un país para ver el detalle."),
    "Few countries pass the minimum-indicators rule with these weights. Raise some weights above zero or lower the minimum.":
        ("Poucos países cumprem a regra do mínimo de indicadores com estes pesos. Aumente alguns pesos acima de zero ou reduza o mínimo.",
         "Pocos países cumplen la regla del mínimo de indicadores con estos pesos. Sube algunos pesos por encima de cero o reduce el mínimo."),
    "Most and least vulnerable": ("Mais e menos vulneráveis", "Más y menos vulnerables"),
    "Most vulnerable (score)": ("Mais vulneráveis (pontuação)", "Más vulnerables (puntuación)"), "Least vulnerable (score)": ("Menos vulneráveis (pontuação)", "Menos vulnerables (puntuación)"),
    "Back-test: does the score predict trouble?": ("Teste retroativo: a pontuação prevê problemas?", "Prueba retrospectiva: ¿predice problemas la puntuación?"),
    "Method": ("Método", "Método"),
    # back-test
    "Question: in {a}-{b}, across {c} countries (JST data), did a high score predict a systemic banking crisis starting in the next two years? Measured by AUROC: 0.5 = no better than chance, 1 = perfect.":
        ("Pergunta: em {a}-{b}, em {c} países (dados JST), uma pontuação alta previu uma crise bancária sistêmica nos dois anos seguintes? Medido por AUROC: 0,5 = não melhor que o acaso, 1 = perfeito.",
         "Pregunta: en {a}-{b}, en {c} países (datos JST), ¿una puntuación alta predijo una crisis bancaria sistémica en los dos años siguientes? Medido con AUROC: 0,5 = no mejor que el azar, 1 = perfecto."),
    "all years": ("todos os anos", "todos los años"), "excluding wars": ("sem as guerras", "sin las guerras"),
    "Public debt / GDP": ("Dívida pública / PIB", "Deuda pública / PIB"),
    "Fiscal balance (revenue minus spending)": ("Resultado fiscal (receita menos gasto)", "Saldo fiscal (ingresos menos gasto)"),
    "Current account / GDP": ("Conta corrente / PIB", "Cuenta corriente / PIB"), "Inflation": ("Inflação", "Inflación"),
    "Equal-weight composite of the four": ("Composto de peso igual dos quatro", "Compuesto de peso igual de los cuatro"),
    "{n1} crisis onsets among {n} country-years (all years). Brackets: 95% interval from resampling whole countries 300 times.":
        ("{n1} inícios de crise entre {n} países-ano (todos os anos). Entre parênteses: intervalo de 95% obtido reamostrando países inteiros 300 vezes.",
         "{n1} inicios de crisis entre {n} países-año (todos los años). Entre paréntesis: intervalo del 95% obtenido remuestreando países enteros 300 veces."),
    "Reading it honestly.": ("Lendo com honestidade.", "Leyéndolo con honestidad."),
    "The composite is only slightly better than a coin flip, and public debt alone is no better than one. Of the four, the current account and inflation carry the little signal there is. Fiscal ratios describe a state's capacity to pay; banking crises in this sample are driven by other things (credit booms, bank funding). So read the score as a map of fiscal and external vulnerability, not as a crisis alarm.":
        ("O composto é apenas um pouco melhor que cara ou coroa, e a dívida pública sozinha não é melhor. Dos quatro, a conta corrente e a inflação carregam o pouco de sinal que existe. Os indicadores fiscais descrevem a capacidade de pagamento de um Estado; as crises bancárias desta amostra são movidas por outras coisas (booms de crédito, financiamento dos bancos). Leia a pontuação como um mapa de vulnerabilidade fiscal e externa, não como um alarme de crise.",
         "El compuesto es solo un poco mejor que lanzar una moneda, y la deuda pública por sí sola no lo es. De los cuatro, la cuenta corriente y la inflación aportan la poca señal que hay. Los ratios fiscales describen la capacidad de pago de un Estado; las crisis bancarias de esta muestra obedecen a otras cosas (auges del crédito, financiación bancaria). Lee la puntuación como un mapa de vulnerabilidad fiscal y externa, no como una alarma de crisis."),
    "Limits: 18 rich countries, banking crises only, four of the ten indicators (the others do not exist in the JST data), no modern defaults or IMF programmes yet. Next step: add sovereign default and IMF-programme outcomes and JST credit variables, then test all ten.":
        ("Limites: 18 países ricos, apenas crises bancárias, quatro dos dez indicadores (os outros não existem nos dados JST), ainda sem calotes modernos nem programas do FMI. Próximo passo: acrescentar calotes soberanos, programas do FMI e variáveis de crédito do JST, e testar os dez.",
         "Límites: 18 países ricos, solo crisis bancarias, cuatro de los diez indicadores (los demás no existen en los datos JST), aún sin impagos modernos ni programas del FMI. Siguiente paso: añadir impagos soberanos, programas del FMI y variables de crédito del JST, y probar los diez."),
    "1. Ten indicators in three groups (fiscal, external, prices and credit), each oriented so that higher means more vulnerable. 2. Each year, every country is ranked on each indicator against all others with data; the rank becomes a 0-100 percentile (ties share a rank). 3. The score is the weighted mean of the percentiles available for that country; a country needs a minimum number of indicators. 4. Percentiles make the score robust to outliers (a few countries with inflation above 100% do not flatten everyone else) but also mean that it is relative: in a year when every country is fragile the top still scores 100.":
        ("1. Dez indicadores em três grupos (fiscal, externo, preços e crédito), cada um orientado de modo que maior signifique mais vulnerável. 2. Cada ano, cada país é classificado em cada indicador frente aos demais com dados; a posição vira um percentil de 0 a 100 (empates dividem a posição). 3. A pontuação é a média ponderada dos percentis disponíveis para o país; é preciso um número mínimo de indicadores. 4. Os percentis tornam a pontuação robusta a valores extremos (poucos países com inflação acima de 100% não achatam todos os outros), mas também a tornam relativa: num ano em que todos os países são frágeis, o topo ainda recebe 100.",
         "1. Diez indicadores en tres grupos (fiscal, externo, precios y crédito), cada uno orientado de modo que mayor signifique más vulnerable. 2. Cada año, cada país se clasifica en cada indicador frente a los demás con datos; la posición se convierte en un percentil de 0 a 100 (los empates comparten posición). 3. La puntuación es la media ponderada de los percentiles disponibles para ese país; se exige un número mínimo de indicadores. 4. Los percentiles hacen la puntuación robusta a valores extremos (unos pocos países con inflación superior al 100% no aplastan al resto), pero también la hacen relativa: en un año en que todos los países son frágiles, el primero sigue recibiendo 100."),

    # Allianz Trade
    "Allianz Trade country grade": ("Nota-país da Allianz Trade", "Calificación país de Allianz Trade"),
    "Allianz Trade country risk level": ("Nível de risco-país da Allianz Trade", "Nivel de riesgo país de Allianz Trade"),
    "Allianz rating scaled 0-100 (100 = highest risk)": ("Classificação da Allianz em escala 0-100 (100 = maior risco)", "Calificación de Allianz en escala 0-100 (100 = mayor riesgo)"),
    "Country grade (AA lowest risk, D highest)": ("Nota-país (AA menor risco, D maior)", "Calificación país (AA menor riesgo, D mayor)"),
    "Country risk level (1 lowest, 4 highest)": ("Nível de risco-país (1 menor, 4 maior)", "Nivel de riesgo país (1 menor, 4 mayor)"),
    "Low": ("Baixo", "Bajo"), "Medium": ("Médio", "Medio"), "Sensitive": ("Sensível", "Sensible"), "High": ("Alto", "Alto"),
    "Not year-specific.": ("Não varia por ano.", "No varía por año."),
    "A single quarterly snapshot published by Allianz Trade, not a time series: the year slider does not change it. It rates the risk that companies in a country do not pay, so it also reflects the business environment and political risk.":
        ("Uma única foto trimestral publicada pela Allianz Trade, não uma série temporal: o controle de ano não a altera. Mede o risco de empresas de um país não pagarem, então também reflete o ambiente de negócios e o risco político.",
         "Una única instantánea trimestral publicada por Allianz Trade, no una serie temporal: el control de año no la modifica. Mide el riesgo de que las empresas de un país no paguen, por lo que también refleja el entorno empresarial y el riesgo político."),
    "Comparison with Allianz Trade country risk ratings": ("Comparação com as classificações de risco-país da Allianz Trade", "Comparación con las calificaciones de riesgo país de Allianz Trade"),
    "Rank correlation (Spearman) between this score ({y}, current weights) and Allianz Trade, {n} countries in both: country grade {g}; country risk level {l}.":
        ("Correlação de postos (Spearman) entre esta pontuação ({y}, pesos atuais) e a Allianz Trade, {n} países em ambas: nota-país {g}; nível de risco-país {l}.",
         "Correlación de rangos (Spearman) entre esta puntuación ({y}, pesos actuales) y Allianz Trade, {n} países en ambas: calificación país {g}; nivel de riesgo país {l}."),
    "score {s}, grade {g}": ("pontuação {s}, nota {g}", "puntuación {s}, calificación {g}"),
    "Scored more vulnerable than Allianz Trade rates them": ("Pontuados como mais vulneráveis do que a Allianz Trade os classifica", "Puntuados como más vulnerables de lo que los califica Allianz Trade"),
    "Scored less vulnerable than Allianz Trade rates them": ("Pontuados como menos vulneráveis do que a Allianz Trade os classifica", "Puntuados como menos vulnerables de lo que los califica Allianz Trade"),
    "Allianz Trade ratings are a single snapshot ({r}); compare with the latest year. They rate non-payment risk of companies including business environment and political risk, so differences are expected, not errors. Allianz Trade publishes no free history, so this cannot be back-tested.":
        ("As classificações da Allianz Trade são uma única foto ({r}); compare com o ano mais recente. Medem o risco de inadimplência de empresas, incluindo ambiente de negócios e risco político, então diferenças são esperadas, não erros. A Allianz Trade não publica histórico gratuito, então isto não pode ser testado retroativamente.",
         "Las calificaciones de Allianz Trade son una única instantánea ({r}); compáralas con el último año. Miden el riesgo de impago de las empresas, incluido el entorno empresarial y el riesgo político, así que las diferencias son esperables, no errores. Allianz Trade no publica un histórico gratuito, por lo que esto no se puede contrastar retrospectivamente."),
    "Allianz Trade ratings are for personal use only: remove them (INCLUDE_ALLIANZ = False) before sharing this page.":
        ("As classificações da Allianz Trade são só para uso pessoal: remova-as (INCLUDE_ALLIANZ = False) antes de compartilhar esta página.",
         "Las calificaciones de Allianz Trade son solo para uso personal: quítalas (INCLUDE_ALLIANZ = False) antes de compartir esta página."),
}
