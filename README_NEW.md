# 📊 File Ingestion Python - Data Cleaning Pipeline

**Um pipeline robusto, modularizado e testado para limpeza de dados estruturados em múltiplos formatos.**

## 🎯 O Problema

Você tem arquivos com dados "da vida real" que precisam ser processados:
- Colunas desnecessárias (data_nascimento, estado_civil, etc)
- Dados bagunçados e desorganizados
- Múltiplos formatos (.csv, .xlsx, .docx, .txt)
- Espaços vazios e dados faltantes
- Até 10.000+ linhas

Tudo isso precisa ser normalizado para: **`nome | endereço | email | estado`**

## ✅ A Solução

Este projeto implementa uma solução em **5 camadas independentes e testadas**:

```
📥 Entrada (múltiplos formatos)
    ↓
🔀 Detecção de Orientação (linhas vs colunas)
    ↓
🎯 Extração de Entidades (regex + heurísticas)
    ↓
✔️ Validação e Limpeza
    ↓
📤 Saída (formato padronizado + relatórios)
```

## 🚀 Quick Start

```bash
# 1. Clonar/preparar ambiente
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Executar com dados de teste
python src/main.py

# 3. Ver demonstração visual
python demo.py

# 4. Rodar testes
python tests/test_modules.py
```

## 📊 Exemplo Real

### INPUT (Dados bagunçados)
```
João Silva | Rua A, 123 | joao@email.com | SP | data_irrelevante
nome,endereço,email,estado,telefone
Maria dos Santos,Av Paulista 456,maria.santos@email.com,RJ,11999999999
```

### OUTPUT (Dados limpos)
```
João Silva | Rua A, 123 | joao@email.com | SP
Maria dos Santos | Av Paulista 456 | maria.santos@email.com | RJ
```

## 📁 Estrutura

```
src/
├── readers.py              # Leitura de .csv, .xlsx, .docx, .txt
├── orientation_detector.py # Detecta dados transpostos
├── extractor.py            # Extrai nome, email, endereço, estado
├── cleaner.py              # Valida e marca campos inválidos
├── pipeline.py             # Orquestra todo o fluxo
└── main.py                 # Script de execução

tests/
└── test_modules.py         # Testes unitários

data/
├── input/                  # Seus arquivos de entrada
├── output/                 # Dados limpos (_cleaned.txt)
└── validation/             # Relatórios (.csv + .txt)
```

## 🧪 Testes

```bash
python tests/test_modules.py
```

Cobertura: ✅ Emails, ✅ Estados, ✅ Nomes, ✅ Endereços, ✅ Orientação

## 🎛️ Usando em Seu Projeto

```python
from src.pipeline import DataCleaningPipeline

pipeline = DataCleaningPipeline()
output_file = pipeline.process_file('seu_arquivo.csv')
```

## 📚 Documentação

Veja [DOCUMENTATION.md](DOCUMENTATION.md) para:
- Arquitetura completa
- API de cada módulo
- Casos de uso avançados
- Personalizações

---

**Última atualização:** 31 de Maio de 2026
