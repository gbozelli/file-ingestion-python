"""
Pipeline Principal: Orquestra o processo completo de limpeza de dados.
"""

import csv
from typing import List, Dict, Tuple
from pathlib import Path

from readers import FileReader
from orientation_detector import OrientationDetector
from extractor import EntityExtractor
from cleaner import DataCleaner


class DataCleaningPipeline:
    """Pipeline completo de limpeza de dados."""
    
    def __init__(self, output_dir: str = 'data/output', validation_dir: str = 'data/validation'):
        self.output_dir = Path(output_dir)
        self.validation_dir = Path(validation_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.validation_dir.mkdir(parents=True, exist_ok=True)
        
        self.stats = {
            'total_lines': 0,
            'valid_records': 0,
            'partial_valid_records': 0,
            'invalid_records': 0,
            'errors': []
        }
        self.processed_data = []
        self.validation_logs = []
    
    def process_file(self, filepath: str, verbose: bool = False) -> str:
        """
        Processa um arquivo completo através do pipeline.
        
        Args:
            filepath: Caminho do arquivo de entrada
            verbose: Se True, imprime logs detalhados
        
        Returns:
            Caminho do arquivo de saída
        """
        print("\n" + "="*70)
        print("🚀 INICIANDO PIPELINE DE LIMPEZA DE DADOS")
        print("="*70 + "\n")
        
        try:
            # PASSO 1: Leitura
            print("📌 PASSO 1: LEITURA DO ARQUIVO")
            print("-" * 70)
            lines = FileReader.read_file(filepath)
            self.stats['total_lines'] = len(lines)
            
            if verbose:
                print("🔍 Primeiras 3 linhas lidas:")
                for i, line in enumerate(lines[:3]):
                    print(f"   {i+1}: {line[:100]}...")
            
            # PASSO 2: Detecção de Orientação
            print("\n📌 PASSO 2: DETECÇÃO DE ORIENTAÇÃO")
            print("-" * 70)
            lines_corrected, orientation = OrientationDetector.detect_and_correct_orientation(lines)
            print(f"   Orientação detectada: {orientation}")
            
            if orientation == 'colunas (transposto)':
                print(f"   ⚠️  Dados transpostos detectados!")
                print(f"   ✅ Linhas reorganizadas: {len(lines)} → {len(lines_corrected)}")
                lines = lines_corrected
            
            if verbose:
                print("🔍 Primeiras 3 linhas após correção:")
                for i, line in enumerate(lines[:3]):
                    print(f"   {i+1}: {line[:100]}...")
            
            # PASSO 3: Extração e Limpeza
            print("\n📌 PASSO 3: EXTRAÇÃO E LIMPEZA DE DADOS")
            print("-" * 70)
            
            for idx, line in enumerate(lines):
                try:
                    # Extrair entidades
                    entities = EntityExtractor.extract_entities(line, verbose=verbose and idx < 2)
                    
                    # Limpar e validar
                    cleaned_entities = DataCleaner.clean_entities(entities)
                    is_valid = DataCleaner.check_is_valid_record(cleaned_entities)
                    
                    # Obter valores finais
                    output_values = DataCleaner.get_output_values(cleaned_entities)
                    output_line = DataCleaner.create_output_line(output_values)
                    
                    # Gerar relatório de validação
                    validation_report = DataCleaner.get_validation_report(cleaned_entities)
                    
                    # Armazenar resultados
                    self.processed_data.append({
                        'input_line': line,
                        'output_line': output_line,
                        'entities': entities,
                        'cleaned': output_values,
                        'validation': validation_report,
                        'is_valid': is_valid
                    })
                    
                    self.validation_logs.append({
                        'line_num': idx + 1,
                        'input': line[:100],
                        'output': output_line[:100],
                        'status': validation_report
                    })
                    
                    # Atualizar estatísticas
                    if is_valid:
                        self.stats['valid_records'] += 1
                    else:
                        all_valid_count = sum(1 for is_v, _ in cleaned_entities.values() if is_v)
                        if all_valid_count > 0:
                            self.stats['partial_valid_records'] += 1
                        else:
                            self.stats['invalid_records'] += 1
                    
                except Exception as e:
                    self.stats['errors'].append(f"Linha {idx + 1}: {str(e)}")
                    if verbose:
                        print(f"   ❌ Erro processando linha {idx + 1}: {str(e)}")
            
            print(f"   ✅ {len(self.processed_data)} linhas processadas\n")
            
            # PASSO 4: Escrita dos arquivos de saída
            print("📌 PASSO 4: ESCRITA DOS ARQUIVOS DE SAÍDA")
            print("-" * 70)
            
            output_file = self._write_output_file(filepath)
            validation_file = self._write_validation_file(filepath)
            stats_file = self._write_stats_file(filepath)
            
            # PASSO 5: Relatório Final
            print("\n📌 PASSO 5: RELATÓRIO FINAL")
            print("-" * 70)
            self._print_stats()
            
            print("\n" + "="*70)
            print("✅ PIPELINE CONCLUÍDO COM SUCESSO!")
            print("="*70)
            print(f"\n📁 Arquivos gerados:")
            print(f"   Output: {output_file}")
            print(f"   Validação: {validation_file}")
            print(f"   Estatísticas: {stats_file}")
            
            return str(output_file)
        
        except Exception as e:
            print(f"\n❌ ERRO NO PIPELINE: {str(e)}")
            raise
    
    def _write_output_file(self, input_filepath: str) -> Path:
        """Escreve arquivo de saída formatado."""
        base_name = Path(input_filepath).stem
        output_file = self.output_dir / f"{base_name}_cleaned.txt"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            for record in self.processed_data:
                f.write(record['output_line'] + '\n')
        
        print(f"   ✅ Arquivo de saída: {output_file}")
        print(f"      Registros: {len(self.processed_data)}")
        
        return output_file
    
    def _write_validation_file(self, input_filepath: str) -> Path:
        """Escreve arquivo de validação detalhado."""
        base_name = Path(input_filepath).stem
        validation_file = self.validation_dir / f"{base_name}_validation.csv"
        
        fieldnames = ['line_num', 'input_line', 'output_line', 'name_status', 
                     'address_status', 'email_status', 'state_status', 'record_usable']
        
        with open(validation_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for record in self.processed_data:
                log = self.validation_logs[self.processed_data.index(record)]
                row = {
                    'line_num': log['line_num'],
                    'input_line': log['input'][:80],
                    'output_line': log['output'][:80],
                    'name_status': record['validation']['name_status'],
                    'address_status': record['validation']['address_status'],
                    'email_status': record['validation']['email_status'],
                    'state_status': record['validation']['state_status'],
                    'record_usable': record['validation']['record_usable']
                }
                writer.writerow(row)
        
        print(f"   ✅ Arquivo de validação: {validation_file}")
        
        return validation_file
    
    def _write_stats_file(self, input_filepath: str) -> Path:
        """Escreve arquivo com estatísticas."""
        base_name = Path(input_filepath).stem
        stats_file = self.validation_dir / f"{base_name}_stats.txt"
        
        with open(stats_file, 'w', encoding='utf-8') as f:
            f.write("ESTATÍSTICAS DO PROCESSAMENTO\n")
            f.write("=" * 70 + "\n\n")
            f.write(f"Arquivo de entrada: {input_filepath}\n")
            f.write(f"Linhas totais: {self.stats['total_lines']}\n")
            f.write(f"Registros completamente válidos: {self.stats['valid_records']}\n")
            f.write(f"Registros parcialmente válidos: {self.stats['partial_valid_records']}\n")
            f.write(f"Registros inválidos: {self.stats['invalid_records']}\n")
            
            if self.stats['errors']:
                f.write(f"\nErros ({len(self.stats['errors'])}):\n")
                for error in self.stats['errors'][:10]:
                    f.write(f"  - {error}\n")
                if len(self.stats['errors']) > 10:
                    f.write(f"  ... e mais {len(self.stats['errors']) - 10} erros\n")
        
        print(f"   ✅ Arquivo de estatísticas: {stats_file}")
        
        return stats_file
    
    def _print_stats(self):
        """Imprime estatísticas no console."""
        print(f"\n   📊 Estatísticas:")
        print(f"      • Linhas processadas: {self.stats['total_lines']}")
        print(f"      • Registros válidos: {self.stats['valid_records']} ({self._percent(self.stats['valid_records'], self.stats['total_lines'])}%)")
        print(f"      • Registros parcialmente válidos: {self.stats['partial_valid_records']} ({self._percent(self.stats['partial_valid_records'], self.stats['total_lines'])}%)")
        print(f"      • Registros inválidos: {self.stats['invalid_records']} ({self._percent(self.stats['invalid_records'], self.stats['total_lines'])}%)")
        
        if self.stats['errors']:
            print(f"      • Erros: {len(self.stats['errors'])}")
    
    @staticmethod
    def _percent(num, total):
        """Calcula percentual."""
        return round((num / total) * 100) if total > 0 else 0
