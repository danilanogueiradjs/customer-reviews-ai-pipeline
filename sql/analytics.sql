-- 1. Média de avaliação, preço médio e total de reviews por categoria
SELECT
    p.categoria,
    COUNT(a.avaliacao_id) AS total_avaliacoes,
    ROUND(AVG(a.nota), 2) AS media_nota,
    ROUND(AVG(p.preco), 2) AS preco_medio
FROM produtos p
INNER JOIN avaliacoes a ON p.produto_id = a.produto_id
GROUP BY p.categoria
ORDER BY media_nota DESC;

-- 2. Avaliações críticas (nota menor ou igual a 2) para análise de insatisfação
SELECT
    p.titulo AS produto,
    p.categoria,
    a.nota,
    a.comentario,
    a.data_avaliacao,
    a.cliente_contato
FROM avaliacoes a
INNER JOIN produtos p ON a.produto_id = p.produto_id
WHERE a.nota <= 2
ORDER BY a.data_avaliacao DESC;