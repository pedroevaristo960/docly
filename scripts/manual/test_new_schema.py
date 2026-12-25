#!/usr/bin/env python3
"""
Teste rápido do novo sistema de análise com schema simplificado
"""
import asyncio
import httpx

async def quick_test():
    base_url = "http://127.0.0.1:8000"
    
    # Documento de teste
    test_invoice = """
    INVOICE #INV-2026-001
    
    SUPPLIER:
    TechCorp Brasil S.A.
    Tax ID: 12.345.678/0001-99
    
    ISSUE DATE: 2026-04-20
    DUE DATE: 2026-05-20
    CURRENCY: BRL
    
    ITEMS:
    1. Serviço de Consultoria - Qty 40 hrs - Price R$150/hr - Total: R$6.000,00
    2. Suporte Técnico - Qty 1 mo - Price R$2.000 - Total: R$2.000,00
    
    SUBTOTAL: R$8.000,00
    TAX (15%): R$1.200,00
    DISCOUNT: R$0,00
    TOTAL: R$9.200,00
    """

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{base_url}/api/v1/analysis/analyze/text",
                json={"texto": test_invoice, "document_type": "invoice"},
            )
            
            if response.status_code == 200:
                result = response.json()
                print("✅ NOVO FORMATO FUNCIONANDO!")
                print("\n📊 Estrutura da resposta:")
                import json
                analysis = result.get("analysis", {})
                print(json.dumps(analysis, indent=2, ensure_ascii=False))
            else:
                print(f"❌ Erro: {response.status_code}")
                print(response.text)
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    asyncio.run(quick_test())
