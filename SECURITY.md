# Segurança

## Comunicar uma falha

**Não descrevas a falha numa issue nem num pull request.**

1. No GitHub, abre **Security → Report a vulnerability**, se a opção estiver disponível.
2. Se não estiver, abre uma issue só com o título "Pedido de contacto de segurança", sem detalhes, e o proprietário indica um canal privado.

Inclui a versão ou commit, os passos para reproduzir e o impacto. Dá tempo para a correção antes de divulgares seja o que for.

## Regras para testar

Testa apenas na tua instalação local, com dados fictícios. Não é permitido testar o serviço em produção, aceder a dados de outras pessoas nem degradar o serviço.

Interessam sobretudo falhas de isolamento entre empresas, autenticação, escalada de papéis, acesso a ficheiros e exposição de segredos.

## Versões suportadas

Só a versão mais recente do ramo `main` recebe correções.

## Para quem opera o Docly

- Usa uma `SECRET_KEY` aleatória e diferente em cada ambiente. Mudá-la invalida todos os tokens.
- Define `CORS_ORIGINS` com o URL do frontend, em vez de `*`.
- Serve a API apenas por HTTPS.
- Os documentos processados são enviados ao fornecedor de IA configurado. Informa os clientes e confirma que o podes fazer.
- Se uma chave for exposta, revoga-a. Apagá-la do Git não chega.
