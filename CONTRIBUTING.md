# Contribuindo com o icogne

Obrigado por contribuir. A documentação técnica e o código-fonte usam português do Brasil; o projeto também mantém um README em inglês.

## Antes de abrir uma alteração

Leia o roteiro e os registros de decisões de arquitetura (ADRs) em `docs/`. Mantenha as alterações com escopo limitado a uma etapa sempre que possível, adicione testes para o comportamento e documente decisões não triviais em um ADR.

## Regras de desenvolvimento

Use Python 3.11 ou superior. Rode `make check` antes de commitar quando as ferramentas estiverem disponíveis. Não commite arquivos `.env`, credenciais, modelos, dados locais, segredos gerados nem arquivos maiores que 5 MB. Testes de integração que exigem serviços externos devem ser marcados separadamente dos testes unitários.

## Commits e pull requests

Use Commits Convencionais em português, por exemplo `feat(ledger): adiciona registros de evidências imutáveis`. Inclua a etapa do roteiro no corpo do commit. Pull requests devem explicar a alteração, testes executados, riscos e qualquer trabalho de acompanhamento. Nunca reescreva o histórico publicado nem use force-pushes.
