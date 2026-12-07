SELECT 'dim_departamento' AS tabela, count(*) AS total FROM dw.dim_departamento
UNION ALL
SELECT 'dim_semestre' AS tabela, count(*) AS total FROM dw.dim_semestre
UNION ALL
SELECT 'dim_disciplina' AS tabela, count(*) AS total FROM dw.dim_disciplina
UNION ALL
SELECT 'dim_professor' AS tabela, count(*) AS total FROM dw.dim_professor
UNION ALL
SELECT 'fato_turma' AS tabela, count(*) AS total FROM dw.fato_turma;

SELECT fonte,
       count(*) AS total_linhas,
       count(media_notas) AS com_notas,
       round(avg(media_notas), 2) AS media_geral
FROM dw.fato_turma
GROUP BY fonte
ORDER BY fonte;

SELECT s.ano, s.periodo, count(*) AS total_turmas
FROM dw.fato_turma f
JOIN dw.dim_semestre s USING (sk_semestre)
GROUP BY 1, 2
ORDER BY 1, 2;

SELECT s.ano, s.periodo, d.codigo, p.nome, f.codigo_turma, f.fonte,
       f.num_matriculados, f.media_notas, f.num_aprovados, f.num_reprovados
FROM dw.fato_turma f
JOIN dw.dim_semestre s USING (sk_semestre)
JOIN dw.dim_disciplina d USING (sk_disciplina)
JOIN dw.dim_professor p USING (sk_professor)
WHERE f.fonte IN ('POSTGRES', 'MONGODB')
ORDER BY s.ano DESC, s.periodo DESC, d.codigo, f.codigo_turma;
