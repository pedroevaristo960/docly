# 
import asyncio
import httpx
import json
import base64
import os

async def run_tests():
    base_url = "http://127.0.0.1:8000"
    login_url = f"{base_url}/api/auth/login"
    
    email = "admin@gmail.com"
    password = "admin1234567890"

    print("\n" + "="*50)
    print("🚀 INICIANDO TESTES DA API DOCLY")
    print("="*50)

    # 1. Login
    print("\n[1] Testando Autenticação...")
    token = None
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                login_url, 
                json={"email": email, "password": password},
                timeout=10
            )
            if response.status_code == 200:
                token = response.json().get("access_token")
                print(f"✅ Login bem-sucedido! Token obtido.")
            else:
                print(f"❌ Erro no login: {response.status_code} - {response.text}")
                return
    except Exception as e:
        print(f"❌ Erro de conexão ao tentar fazer login: {e}")
        return

    headers = {"Authorization": f"Bearer {token}"}

    # 2. Health Check Gemini
    print("\n[2] Testando Health Check do Gemini...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{base_url}/api/v1/analysis/health", timeout=10)
            if response.status_code == 200:
                print(f"✅ Gemini Health: {response.json()}")
            else:
                print(f"❌ Gemini Health Erro: {response.status_code}")
    except Exception as e:
        print(f"❌ Erro de conexão Gemini Health: {e}")

    # 3. Teste de Extração de Texto (Simulado Fatura)
    print("\n[3] Testando Extração de Texto (Simulando Fatura)...")
    texto_teste = """
    FATURA #123
    Fornecedor: Papelaria Modelo
    CNPJ: 00.000.000/0001-00
    Data: 20/04/2026
    Item: Papel A4 - Qtd 10 - Val R$ 20,00 - Total R$ 200,00
    Total Geral: R$ 200,00
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/api/v1/analysis/analyze/text",
                json={"texto": texto_teste, "document_type": "invoice"},
                timeout=60
            )
            if response.status_code == 200:
                res_data = response.json()
                print(f"✅ Extração de texto concluída com sucesso!")
                # print(json.dumps(res_data, indent=2))
            else:
                print(f"❌ Erro na extração de texto: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Erro na extração de texto: {e}")

    # 4. Teste de PDF (Simulado se existir arquivo ou apenas estrutura)
    print("\n[4] Testando Extração de PDF...")
    # Tentando encontrar algum PDF no diretório para testar, senão informa
    pdf_files = [f for f in os.listdir('.') if f.endswith('.pdf')]
    if not pdf_files:
        print("ℹ️ Nenhum arquivo PDF encontrado no diretório raiz para teste real.")
        print("   Vou gerar um log de como seria a chamada.")
    else:
        test_pdf = pdf_files[0]
        print(f"📄 Testando com arquivo: {test_pdf}")
        try:
            with open(test_pdf, "rb") as f:
                files = {"file": (test_pdf, f, "application/pdf")}
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{base_url}/api/v1/analysis/analyze/file",
                        files=files,
                        data={"document_type": "invoice"},
                        timeout=60
                    )
                    if response.status_code == 200:
                        print(f"✅ Extração de PDF ({test_pdf}) concluída!")
                    else:
                        print(f"❌ Erro na extração de PDF: {response.status_code}")
        except Exception as e:
            print(f"❌ Erro ao processar PDF: {e}")

    print("\n" + "="*50)
    print("🏁 TESTES FINALIZADOS")
    print("="*50)

if __name__ == "__main__":
    asyncio.run(run_tests())
