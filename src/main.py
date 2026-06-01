"""
Script Principal: Executa o pipeline de limpeza de dados.
"""

import sys
from pathlib import Path

# Adicionar src ao path para importar módulos
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from pipeline import DataCleaningPipeline


def main():
    """Função principal."""
    
    # Diretório base do projeto (pai do src)
    project_dir = Path(__file__).parent.parent
    
    # Criar instância do pipeline
    pipeline = DataCleaningPipeline(
        output_dir=str(project_dir / 'data/output'),
        validation_dir=str(project_dir / 'data/validation')
    )
    
    # Arquivos de teste
    test_files = [
        'data/input/test_data_clean.txt',
        'data/input/test_data_messy.csv',
        'data/input/test_data_very_messy.txt',
        'data/input/test_data_excel.xlsx',
        'data/input/test_data_docx.docx'
    ]
    
    results = {}
    
    for filepath in test_files:
        full_path = project_dir / filepath
        
        if not full_path.exists():
            print(f"⚠️  Arquivo não encontrado: {full_path}")
            continue
        
        print(f"\n\n{'='*70}")
        print(f"Processando: {filepath}")
        print(f"{'='*70}")
        
        try:
            output_file = pipeline.process_file(str(full_path), verbose=True)
            results[filepath] = {
                'status': 'sucesso',
                'output': output_file,
                'stats': pipeline.stats.copy()
            }
            
            # Reset stats para próximo arquivo
            pipeline.stats = {
                'total_lines': 0,
                'valid_records': 0,
                'partial_valid_records': 0,
                'invalid_records': 0,
                'errors': []
            }
            pipeline.processed_data = []
            pipeline.validation_logs = []
            
        except Exception as e:
            print(f"❌ Erro ao processar {filepath}: {str(e)}")
            results[filepath] = {'status': 'erro', 'erro': str(e)}
    
    # Resumo final
    print("\n\n" + "="*70)
    print("📋 RESUMO FINAL DE TODOS OS ARQUIVOS")
    print("="*70)
    
    for filepath, result in results.items():
        if result['status'] == 'sucesso':
            stats = result['stats']
            print(f"\n✅ {filepath}")
            print(f"   Linhas: {stats['total_lines']}")
            print(f"   Válidas: {stats['valid_records']}")
            print(f"   Parciais: {stats['partial_valid_records']}")
            print(f"   Inválidas: {stats['invalid_records']}")
        else:
            print(f"\n❌ {filepath}: {result['erro']}")
    
    print("\n" + "="*70)
    print("🎉 Processamento concluído!")
    print("="*70)


if __name__ == '__main__':
    main()
