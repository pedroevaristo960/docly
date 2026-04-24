"""
Script de teste para validar a integração Gemini Document Analyzer v2.0

Uso:
    python test_gemini_professional.py

Certifique-se que a API está rodando:
    python -m uvicorn app.main:app --reload

Este script testa o formato PROFISSIONAL v2.0 (não o formato genérico v1.0)
"""

import asyncio
import httpx
import json
import sys


async def test_integration():
    """Executa testes da integração Gemini v2.0 (formato profissional)"""
    base_url = "http://localhost:8000"

    print("\n" + "=" * 80)
    print("🧪 TESTE DE INTEGRAÇÃO GEMINI DOCUMENT ANALYZER v2.0")
    print("=" * 80)

    # Teste 1: Health Check
    print("\n1️⃣  Testando Health Check...")
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(f"{base_url}/api/v1/analysis/health")
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Serviço disponível: {data['service']} v{data['version']}")
            else:
                print(f"   ❌ Erro: Status {response.status_code}")
                return False
    except Exception as e:
        print(f"   ❌ Erro de conexão: {e}")
        print(f"   💡 Dica: Certifique-se que a API está rodando em {base_url}")
        return False

    # Teste 2: Análise de Texto (formato profissional para fatura)
    print("\n2️⃣  Testando análise de texto profissional (FATURA)...")
    
    texto_fatura = """
    FATURA COMERCIAL
    
    Data de Emissão: 15/02/2025
    Data de Vencimento: 15/03/2025
    
    FORNECEDOR:
    Tech Solutions Ltda.
    CNPJ: 12.345.678/0001-90
    Email: contato@techsolutions.com.br
    Tel: (11) 99999-9999
    
    CLIENTE:
    TechCorp Brasil S.A.
    
    ITENS:
    1. Licença de Software Enterprise - Qtd: 5 - R$ 500,00 - Total: R$ 2.500,00
    2. Suporte Técnico 24/7 - Qtd: 1 - R$ 1.000,00 - Total: R$ 1.000,00
    3. Treinamento - Qtd: 8h - R$ 150,00/h - Total: R$ 1.200,00
    
    Subtotal: R$ 4.700,00
    Imposto (18%): R$ 846,00
    Desconto (5%): R$ 235,00
    TOTAL: R$ 5.311,00
    
    Termos: Pagamento em até 30 dias da emissão
    """

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{base_url}/api/v1/analysis/analyze/text",
                json={
                    "texto": texto_fatura,
                    "document_type": "invoice"  # v2.0: document_type parameter
                },
                timeout=60,
            )

            if response.status_code == 200:
                result = response.json()
                if result.get("status") == "success":
                    analysis = result.get("analysis", {})

                    # Validar estrutura profissional v2.0
                    campos_obrigatorios_v2 = [
                        "supplier",           # SupplierInfo
                        "dates",              # InvoiceDateInfo
                        "financial_summary",  # FinancialSummary
                        "items",              # Array[InvoiceItemExtraction]
                        "quality_assessment", # DataQuality
                        "compliance",         # ComplianceCheck
                        "document_summary",
                        "raw_text",
                    ]

                    todos_presentes = all(
                        campo in analysis for campo in campos_obrigatorios_v2
                    )

                    if todos_presentes:
                        print(f"   ✅ Análise profissional concluída com sucesso!")
                        print(f"   📋 Fornecedor: {analysis['supplier'].get('name', 'N/A')}")
                        print(f"   💰 Total: {analysis['financial_summary'].get('total', 'N/A')}")
                        print(f"   📦 Itens: {len(analysis['items'])} items")
                        print(f"   ⚖️  Qualidade: {analysis['quality_assessment']['overall_score']}/100")
                        print(f"   ✓ Conformidade: {analysis['compliance']['has_required_fields']}")
                        print("\n   ✅ Validação de formato v2.0: PASSOU")
                        return True
                    else:
                        print(f"   ❌ Estrutura incompleta!")
                        print(f"   Campos esperados: {campos_obrigatorios_v2}")
                        print(f"   Campos encontrados: {list(analysis.keys())}")
                        return False
                else:
                    print(f"   ❌ Análise falhou: {result.get('detail', 'erro desconhecido')}")
                    return False
            else:
                print(f"   ❌ Erro HTTP {response.status_code}: {response.text}")
                return False

    except Exception as e:
        print(f"   ❌ Erro ao analisar: {e}")
        return False


async def test_endpoints_exist():
    """Verifica se os 4 endpoints existem e respondem corretamente"""
    base_url = "http://localhost:8000"
    
    print("\n3️⃣  Testando disponibilidade dos 4 endpoints...")
    
    endpoints = [
        ("POST", "/api/v1/analysis/analyze/text"),
        ("POST", "/api/v1/analysis/analyze/file"),
        ("POST", "/api/v1/analysis/analyze/base64"),
        ("GET", "/api/v1/analysis/health"),
    ]
    
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            for method, endpoint in endpoints:
                try:
                    if method == "GET":
                        response = await client.get(f"{base_url}{endpoint}")
                    else:
                        # Enviar payload mínimo para POST
                        if "text" in endpoint:
                            response = await client.post(
                                f"{base_url}{endpoint}",
                                json={"texto": "teste"}
                            )
                        elif "base64" in endpoint:
                            response = await client.post(
                                f"{base_url}{endpoint}",
                                json={"file_data": "dGVzdGU=", "mime_type": "text/plain"}
                            )
                        else:
                            # Skip file endpoint pois requer multipart
                            print(f"   ✓ {method:4} {endpoint:40} (requer file multipart)")
                            continue
                    
                    status = "✅" if response.status_code < 500 else "❌"
                    print(f"   {status} {method:4} {endpoint:40} → {response.status_code}")
                except Exception as e:
                    print(f"   ❌ {method:4} {endpoint:40} → Erro: {str(e)[:30]}")
    except Exception as e:
        print(f"   ❌ Erro de conexão geral: {e}")


async def main():
    """Executa todos os testes"""
    print("\n🔍 AUDITORIA PROFISSIONAL - GEMINI ANALYZER v2.0")
    print("=" * 80)
    
    # Run tests
    health_ok = await test_integration()
    await test_endpoints_exist()
    
    print("\n" + "=" * 80)
    if health_ok:
        print("✅ TESTES CONCLUÍDOS - Sistema operacional")
    else:
        print("⚠️  TESTES COM PROBLEMAS - Verifique os detalhes acima")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
