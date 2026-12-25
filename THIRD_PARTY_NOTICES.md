# Componentes de terceiros

O Docly usa as bibliotecas abaixo, que pertencem aos respetivos autores e mantêm as suas próprias licenças. A [LICENSE](./LICENSE) do Docly não se aplica a elas. São instaladas pelo `pip` e não estão copiadas neste repositório.

Licenças declaradas no PyPI para as versões fixadas em `requirements.txt` e `requirements-dev.txt`, consultadas em 25 de dezembro de 2026.

| Licença | Bibliotecas |
|---|---|
| MIT | alembic, annotated-doc, annotated-types, anyio, charset-normalizer, et_xmlfile, fastapi, h11, Mako, openpyxl, pydantic, pydantic-settings, pydantic_core, PyJWT, SQLAlchemy, typing-inspection |
| BSD | click, httpcore, httpx, idna, MarkupSafe, passlib, python-dotenv, reportlab, starlette, uvicorn |
| Apache 2.0 | asyncpg, bcrypt, openai, python-multipart |
| MIT e PSF 2.0 | greenlet |
| PSF 2.0 | typing_extensions |
| MIT-CMU | pillow |
| ISC | dnspython |
| Unlicense | email-validator |
| MPL 2.0 | certifi |
| LGPL com exceções | psycopg2-binary |
| MIT (só desenvolvimento) | pytest, aiosqlite |

## Notas

- **psycopg2-binary (LGPL)** e **certifi (MPL 2.0)** podem ser usados em software proprietário como dependências separadas. Se forem modificados ou distribuídos com o produto, por exemplo numa imagem Docker, é preciso cumprir as obrigações dessas licenças.
- Quem distribuir o Docly com as dependências incluídas deve juntar os textos das respetivas licenças.
- Os serviços da OpenAI e da Hugging Face, e os modelos usados através deles, têm termos próprios.

Atualiza este ficheiro sempre que uma dependência mudar.
