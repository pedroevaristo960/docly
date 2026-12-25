"""Chamada única à API de chat, com os erros do SDK traduzidos para erros da aplicação."""
import logging

import openai

from app.core.errors import AINotConfiguredError, AIProviderError, AIQuotaError, AIResponseError

logger = logging.getLogger(__name__)


async def complete(client: openai.AsyncOpenAI, **params) -> tuple[str, dict]:
    """Devolve (texto, {"input", "output", "total"})."""
    try:
        response = await client.chat.completions.create(**params)
    except openai.RateLimitError as exc:
        logger.error("Quota/limite da IA excedido: %s", exc)
        raise AIQuotaError("Quota do serviço de IA excedida. Tenta mais tarde") from exc
    except openai.AuthenticationError as exc:
        logger.error("Chave de IA rejeitada: %s", exc)
        raise AINotConfiguredError("A chave do serviço de IA é inválida") from exc
    except openai.OpenAIError as exc:
        logger.error("Falha na chamada à IA: %s", exc)
        raise AIProviderError("O serviço de IA não conseguiu processar o pedido") from exc

    choice = response.choices[0] if response.choices else None
    if choice is None or not choice.message.content:
        raise AIResponseError("A IA não devolveu conteúdo")
    if choice.finish_reason == "length":
        raise AIResponseError("O documento é demasiado extenso para ser analisado de uma só vez")

    usage = response.usage
    return choice.message.content, {
        "input": usage.prompt_tokens if usage else None,
        "output": usage.completion_tokens if usage else None,
        "total": usage.total_tokens if usage else None,
    }
