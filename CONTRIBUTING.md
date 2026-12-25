# Contribuir para o Docly

O Docly é um projeto **proprietário** de Pedro Tchandjangombe. Podes propor melhorias, mas antes de começar tens de concordar com duas coisas:

- **[LICENSE](./LICENSE):** o fork serve apenas para preparar contribuições. Uso comercial, em produção ou em produtos próprios exige autorização escrita.
- **[CLA](./CLA.md):** os direitos sobre o que contribuis passam para o proprietário, sem pagamento.

Se não concordas com alguma destas condições, não faças fork nem submetas código.

## Antes de escrever código

Abre uma issue para erros e propostas, e espera pela resposta antes de começares algo grande. As falhas de segurança seguem outro caminho: vê [SECURITY.md](./SECURITY.md).

## Preparar o ambiente

1. Faz fork no GitHub e clona o teu fork.
2. Segue a secção "Começar" do [README](./README.md).
3. Instala as dependências de desenvolvimento e corre os testes:

```bash
pip install -r requirements-dev.txt
pytest
```

4. Cria um ramo a partir de `main`: `git switch -c feat/nome-curto`.

A organização do código está em [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md).

## Regras do código

- **Isolamento entre empresas:** nas rotas usa `service.get_for_user(...)` para obter um registo e `company_scope(...)` para filtrar listagens. Um `get_by_id` só é aceitável em rotas exclusivas de superadmin.
- **Camadas:** as rotas tratam do HTTP, os serviços das regras de negócio e os repositórios do acesso a dados.
- **Erros:** lança as exceções de `app/core/errors.py`, para manter o formato único de resposta.
- **Base de dados:** qualquer alteração aos modelos leva uma migração Alembic, com `upgrade` e `downgrade`.
- **Testes:** cada correção ou funcionalidade leva testes. Se mexer em dados de empresas, inclui um teste em que outra empresa recebe `403`. Os testes não podem contactar a OpenAI.
- **Idioma:** mensagens da API e documentação em português.
- **Dependências:** justifica cada dependência nova e indica a licença. Atualiza [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md).
- **Segredos:** nunca incluas `.env`, chaves, faturas reais ou dados pessoais.

## Commits e pull requests

Usa mensagens curtas com prefixo: `feat:`, `fix:`, `docs:`, `refactor:`, `test:` ou `chore:`.

No pull request:

1. aponta para `main` e trata de um só assunto;
2. preenche o modelo e marca a caixa do CLA;
3. confirma que o `pytest` passa;
4. atualiza a [documentação da API](./API_DOCUMENTATION.md) se mudares rotas, campos ou erros.

O proprietário decide o que é integrado e pode pedir alterações ou recusar. A participação segue o [Código de Conduta](./CODE_OF_CONDUCT.md).
