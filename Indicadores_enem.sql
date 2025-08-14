
/* Checar se as tabelas foram carregadas
SELECT COUNT(*) FROM dim_escola;
SELECT COUNT(*) FROM dim_local_prova;
SELECT COUNT(*) FROM dim_participante;
SELECT COUNT(*) FROM dom_dicionario;
SELECT COUNT(*) FROM vw_fato_nota_completa;
SELECT COUNT(*) FROM fato_nota;
SELECT COUNT(*) FROM fato_socioeconomico;
*/


/* Check Aluno com a maior média de notas */
/*
SELECT 
    dp.nu_inscricao,
    p.nu_nota_cn, 
    p.nu_nota_ch, 
    p.nu_nota_lc, 
    p.nu_nota_mt, 
    r.nu_nota_redacao,
    ROUND(AVG(
        p.nu_nota_cn + 
        p.nu_nota_ch + 
        p.nu_nota_lc + 
        p.nu_nota_mt + 
        r.nu_nota_redacao
    ) / 5, 1) AS media_aluno
FROM fato_prova_objetiva p
JOIN fato_redacao r ON p.id_participante = r.id_participante
JOIN dim_participante dp ON p.id_participante = dp.id_participante
where dp.nu_inscricao = 200005996961
GROUP BY dp.nu_inscricao, p.nu_nota_cn, p.nu_nota_ch, p.nu_nota_lc, p.nu_nota_mt, r.nu_nota_redacao;
*/




/*INDICADORES*/

/* Escola com a maior média de notas */
SELECT 
    e.no_municipio_esc,
    ROUND(AVG(
        p.nu_nota_cn + 
        p.nu_nota_ch + 
        p.nu_nota_lc + 
        p.nu_nota_mt + 
        r.nu_nota_redacao
    ) / 5, 1) AS media_geral
FROM fato_prova_objetiva p
JOIN fato_redacao r ON p.id_participante = r.id_participante
JOIN dim_escola e ON p.id_escola = e.id_escola
GROUP BY e.no_municipio_esc
ORDER BY media_geral DESC
LIMIT 1;


/* Aluno com a maior média de notas */
SELECT 
    dp.nu_inscricao,
    ROUND(AVG(
        p.nu_nota_cn + 
        p.nu_nota_ch + 
        p.nu_nota_lc + 
        p.nu_nota_mt + 
        r.nu_nota_redacao
    ) / 5, 1) AS media_aluno
FROM fato_prova_objetiva p
JOIN fato_redacao r ON p.id_participante = r.id_participante
JOIN dim_participante dp ON p.id_participante = dp.id_participante
GROUP BY dp.nu_inscricao
ORDER BY media_aluno DESC
LIMIT 1;


/* Média geral */
SELECT 
	'media_geral' as indicador,
    ROUND(AVG(
        p.nu_nota_cn + 
        p.nu_nota_ch + 
        p.nu_nota_lc + 
        p.nu_nota_mt + 
        r.nu_nota_redacao
    ) / 5, 1) AS media_geral
FROM fato_prova_objetiva p
JOIN fato_redacao r ON p.id_participante = r.id_participante;




/* % de Ausentes */
SELECT 
'% de Ausentes' as indicador,
    ROUND(
        SUM(
            CASE 
                WHEN p.tp_presenca_cn = 0 
                  OR p.tp_presenca_ch = 0 
                  OR p.tp_presenca_lc = 0 
                  OR p.tp_presenca_mt = 0 
                THEN 1 ELSE 0 
            END
        ) * 100.0 / COUNT(*), 1
    ) AS percentual_ausentes
FROM fato_prova_objetiva p;



/* Número total de inscritos */
SELECT 
'Total de inscritos' as indicador,
COUNT(DISTINCT nu_inscricao) AS total_inscritos
FROM dim_participante;



/* Média por disciplina */
SELECT 
    ROUND(AVG(nu_nota_cn), 1) AS media_cn,
    ROUND(AVG(nu_nota_ch), 1) AS media_ch,
    ROUND(AVG(nu_nota_lc), 1) AS media_lc,
    ROUND(AVG(nu_nota_mt), 1) AS media_mt
FROM fato_prova_objetiva;




/* Média por Sexo */
SELECT 
    d.descricao_valor_2 AS sexo,
    ROUND(AVG(
        p.nu_nota_cn + 
        p.nu_nota_ch + 
        p.nu_nota_lc + 
        p.nu_nota_mt + 
        r.nu_nota_redacao
    ) / 5, 1) AS media
FROM fato_prova_objetiva p
JOIN fato_redacao r ON p.id_participante = r.id_participante
JOIN dim_participante dp ON p.id_participante = dp.id_participante
JOIN dom_dicionario d 
    ON d.nome_variavel = 'TP_SEXO' 
   AND d.codigo_valor = dp.tp_sexo
GROUP BY d.descricao_valor_2;




/* Média por Etnia */
SELECT 
    d.descricao_valor_2 AS etnia,
    ROUND(AVG(
        p.nu_nota_cn + 
        p.nu_nota_ch + 
        p.nu_nota_lc + 
        p.nu_nota_mt + 
        r.nu_nota_redacao
    ) / 5, 1) AS media
FROM fato_prova_objetiva p
JOIN fato_redacao r ON p.id_participante = r.id_participante
JOIN dim_participante dp ON p.id_participante = dp.id_participante
JOIN dom_dicionario d 
    ON d.nome_variavel = 'TP_COR_RACA' 
   AND d.codigo_valor = dp.tp_cor_raca
GROUP BY d.descricao_valor_2;


/* 1 - Gere visualizações gráficas que demonstram uma nota como indicador, trazendo as dimensões e os gráficos que melhor possam representar a informação para avaliação do desempenho.*/
SELECT 
    dp.tp_cor_raca AS codigo_etnia,
    dd.descricao_valor_2 AS etnia,
    fpo.nu_nota_cn AS nota_cn,
    fpo.nu_nota_ch AS nota_ch,
    fpo.nu_nota_lc AS nota_lc,
    fpo.nu_nota_mt AS nota_mt
FROM 
    fato_prova_objetiva fpo
JOIN 
    dim_participante dp ON fpo.id_participante = dp.id_participante
LEFT JOIN 
    dom_dicionario dd 
    ON dd.nome_variavel = 'TP_COR_RACA' 
    AND dd.codigo_valor = CAST(dp.tp_cor_raca AS CHAR)
WHERE 
    fpo.nu_nota_cn IS NOT NULL
    AND fpo.nu_nota_ch IS NOT NULL
    AND fpo.nu_nota_lc IS NOT NULL
    AND fpo.nu_nota_mt IS NOT NULL;



/*3 - Gerar visualizações (Data viz) que melhor estratifiquem e demonstremos dados do bloco de DADOS DA REDAÇÃO, verificando o comportamento das notas 4 provas vs.*/

SELECT 
    dp.tp_cor_raca AS codigo_etnia,
    dd.descricao_valor_2 AS etnia,
    fpo.nu_nota_cn AS nota_cn,
    fpo.nu_nota_ch AS nota_ch,
    fpo.nu_nota_lc AS nota_lc,
    fpo.nu_nota_mt AS nota_mt,
    fr.nu_nota_redacao AS nota_redacao
FROM 
    fato_prova_objetiva fpo
JOIN 
    dim_participante dp ON fpo.id_participante = dp.id_participante
LEFT JOIN 
    fato_redacao fr ON fpo.id_participante = fr.id_participante
LEFT JOIN 
    dom_dicionario dd 
    ON dd.nome_variavel = 'TP_COR_RACA' 
    AND dd.codigo_valor = CAST(dp.tp_cor_raca AS CHAR)
WHERE 
    fpo.nu_nota_cn IS NOT NULL
    AND fpo.nu_nota_ch IS NOT NULL
    AND fpo.nu_nota_lc IS NOT NULL
    AND fpo.nu_nota_mt IS NOT NULL
    AND fr.nu_nota_redacao IS NOT NULL;










