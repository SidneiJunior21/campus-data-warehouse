SELECT 'dim_departamento' AS tabela,count(*) AS total FROM dw.dim_departamento
UNION ALL
SELECT 'dim_semestre' AS tabela,count(*) AS total FROM dw.dim_semestre
UNION ALL
SELECT 'dim_disciplina' AS tabela,count(*) AS total FROM dw.dim_disciplina
UNION ALL
SELECT 'dim_professor' AS tabela,count(*) AS total FROM dw.dim_professor
UNION ALL
SELECT 'fato_turma' AS tabela,count(*) AS total FROM dw.fato_turma;
SELECT fonte,count(*) FROM dw.fato_turma GROUP BY fonte;
SELECT s.ano,s.periodo,count(*) FROM dw.fato_turma f JOIN dw.dim_semestre s USING(sk_semestre) GROUP BY 1,2 ORDER BY 1,2;
SELECT count(*) FROM dw.fato_turma WHERE fonte='CSV' AND (media_notas IS NOT NULL OR num_aprovados IS NOT NULL OR num_reprovados IS NOT NULL);
