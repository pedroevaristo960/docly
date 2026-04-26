#!/usr/bin/env python3
"""
Teste do Model Selection Router
Demonstra como o sistema escolhe entre GPT-4 e Gemini automaticamente
"""
import asyncio
import httpx
import json

async def test_model_selection():
    base_url = "http://127.0.0.1:8000"
    
    test_cases = [
        {
            "name": "📊 Caso 1: Documento Complexo com OCR Ruim (→ GPT-4 esperado)",
            "payload": {
                "ocr_quality": "low",
                "complexity": "high",
                "priority": "accuracy",
            }
        },
        {
            "name": "⚡ Caso 2: Fatura Simples, Prioridade em Custo (→ Gemini esperado)",
            "payload": {
                "ocr_quality": "high",
                "complexity": "low",
                "priority": "cost",
            }
        },
        {
            "name": "🎯 Caso 3: Documento Médio, Prioridade em Velocidade (→ Gemini esperado)",
            "payload": {
                "ocr_quality": "medium",
                "complexity": "medium",
                "priority": "speed",
            }
        },
        {
            "name": "💎 Caso 4: Documento Complexo, Qualidade Crítica (→ GPT-4 esperado)",
            "payload": {
                "ocr_quality": "medium",
                "complexity": "high",
                "priority": "accuracy",
            }
        },
        {
            "name": "💰 Caso 5: Alta Qualidade OCR, Custo Baixo (→ Gemini esperado)",
            "payload": {
                "ocr_quality": "high",
                "complexity": "low",
                "priority": "cost",
            }
        }
    ]
    
    print("\n" + "="*80)
    print("🤖 TESTE DO MODEL SELECTION ROUTER")
    print("="*80)
    
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            # Test 1: Health Check
            print("\n[Health Check]")
            response = await client.get(f"{base_url}/api/v1/models/health")
            if response.status_code == 200:
                print("✅ Router disponível")
                health_data = response.json()
                print(f"   Modelos disponíveis: {health_data['available_models']}")
            else:
                print(f"❌ Router indisponível: {response.status_code}")
                return
            
            # Test 2-6: Model Selection
            for i, test_case in enumerate(test_cases, 1):
                print(f"\n{test_case['name']}")
                print(f"   Entrada: {json.dumps(test_case['payload'], indent=14)}")
                
                response = await client.post(
                    f"{base_url}/api/v1/models/select",
                    json=test_case['payload'],
                    timeout=10
                )
                
                if response.status_code == 200:
                    result = response.json()
                    model = result.get('selected_model')
                    confidence = result.get('confidence', 0)
                    reason = result.get('reason', '')
                    
                    model_emoji = "🏆" if model == "gpt-4-turbo" else "⚡"
                    print(f"   ✅ {model_emoji} {model} (confidence: {confidence:.1%})")
                    print(f"      Razão: {reason}")
                else:
                    print(f"   ❌ Erro {response.status_code}: {response.text}")
    
    except Exception as e:
        print(f"❌ Erro de conexão: {e}")
        print(f"   💡 Dica: Certifique-se que a API está rodando em {base_url}")
    
    print("\n" + "="*80)
    print("🏁 TESTES FINALIZADOS")
    print("="*80)


if __name__ == "__main__":
    asyncio.run(test_model_selection())
