"""
Excel File Analyzer
Handles reading, processing, and analyzing Excel files for budget data
"""

import pandas as pd
import numpy as np
from pathlib import Path
from loguru import logger
from typing import Dict, List, Any, Optional, Union
import openpyxl
from openpyxl import load_workbook
import json
from datetime import datetime


class ExcelAnalyzer:
    def __init__(self, data_folder="./devfile"):
        self.data_folder = Path(data_folder)
        self.supported_extensions = ['.xlsx', '.xls', '.csv']
        self.analysis_cache = {}
        
    def file_exists(self, file_path: Union[str, Path]) -> bool:
        """Check if file exists"""
        path = Path(file_path)
        if not path.is_absolute():
            path = self.data_folder / path
        return path.exists() and path.suffix.lower() in self.supported_extensions
    
    def read_excel_file(self, file_path: Union[str, Path]) -> Dict[str, pd.DataFrame]:
        """Read Excel file and return all sheets as DataFrames"""
        try:
            path = Path(file_path)
            
            # Handle relative paths properly
            if not path.is_absolute():
                # Try the current working directory first
                if Path(file_path).exists():
                    path = Path(file_path)
                else:
                    # Then try the data folder
                    path = self.data_folder / path
                
            if not self.file_exists(path):
                logger.error(f"File not found: {path}")
                return {}
            
            logger.info(f"Reading Excel file: {path}")
            
            # Read all sheets
            if path.suffix.lower() == '.csv':
                # Handle CSV files
                df = pd.read_csv(path, encoding='utf-8')
                return {'Sheet1': df}
            else:
                # Handle Excel files
                excel_data = pd.read_excel(path, sheet_name=None, engine='openpyxl')
                return excel_data
                
        except Exception as e:
            logger.error(f"Error reading Excel file {file_path}: {e}")
            return {}
    
    def analyze_ikpa_data(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Analyze IKPA (Indikator Kinerja Pelaksanaan Anggaran) data"""
        try:
            sheets = self.read_excel_file(file_path)
            if not sheets:
                return {'error': 'Could not read file'}
            
            analysis_result = {
                'file_name': Path(file_path).name,
                'analysis_date': datetime.now().isoformat(),
                'sheets_analyzed': list(sheets.keys()),
                'ikpa_analysis': {},
                'summary': {}
            }
            
            for sheet_name, df in sheets.items():
                logger.info(f"Analyzing sheet: {sheet_name}")
                
                # Find IKPA-related columns
                ikpa_columns = self._find_ikpa_columns(df)
                satker_columns = self._find_satker_columns(df)
                
                if ikpa_columns and satker_columns:
                    sheet_analysis = self._analyze_ikpa_sheet(df, ikpa_columns, satker_columns)
                    analysis_result['ikpa_analysis'][sheet_name] = sheet_analysis
                
            # Generate summary
            analysis_result['summary'] = self._generate_ikpa_summary(analysis_result['ikpa_analysis'])
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error analyzing IKPA data: {e}")
            return {'error': str(e)}
    
    def analyze_budget_realization(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """Analyze budget realization data"""
        try:
            sheets = self.read_excel_file(file_path)
            if not sheets:
                return {'error': 'Could not read file'}
            
            analysis_result = {
                'file_name': Path(file_path).name,
                'analysis_date': datetime.now().isoformat(),
                'budget_analysis': {},
                'summary': {}
            }
            
            for sheet_name, df in sheets.items():
                # Find budget-related columns
                budget_columns = self._find_budget_columns(df)
                
                if budget_columns:
                    sheet_analysis = self._analyze_budget_sheet(df, budget_columns)
                    analysis_result['budget_analysis'][sheet_name] = sheet_analysis
            
            # Generate summary
            analysis_result['summary'] = self._generate_budget_summary(analysis_result['budget_analysis'])
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error analyzing budget data: {e}")
            return {'error': str(e)}
    
    def _find_ikpa_columns(self, df: pd.DataFrame) -> List[str]:
        """Find IKPA-related columns in DataFrame"""
        ikpa_keywords = ['ikpa', 'indikator', 'kinerja', 'pelaksanaan', 'nilai', 'skor', 'score']
        columns = []
        
        for col in df.columns:
            col_str = str(col).lower()
            if any(keyword in col_str for keyword in ikpa_keywords):
                # Check if column contains numeric data
                if pd.api.types.is_numeric_dtype(df[col]) or self._is_numeric_column(df[col]):
                    columns.append(col)
        
        return columns
    
    def _find_satker_columns(self, df: pd.DataFrame) -> List[str]:
        """Find satker-related columns in DataFrame"""
        satker_keywords = ['satker', 'satuan kerja', 'unit', 'kode', 'nama', 'instansi']
        columns = []
        
        for col in df.columns:
            col_str = str(col).lower()
            if any(keyword in col_str for keyword in satker_keywords):
                columns.append(col)
        
        return columns
    
    def _find_budget_columns(self, df: pd.DataFrame) -> Dict[str, List[str]]:
        """Find budget-related columns"""
        budget_mapping = {
            'pagu': ['pagu', 'anggaran', 'budget', 'alokasi'],
            'realisasi': ['realisasi', 'belanja', 'pengeluaran', 'spending'],
            'sisa': ['sisa', 'remaining', 'balance'],
            'persentase': ['persentase', 'persen', '%', 'percentage']
        }
        
        found_columns = {}
        
        for category, keywords in budget_mapping.items():
            found_columns[category] = []
            for col in df.columns:
                col_str = str(col).lower()
                if any(keyword in col_str for keyword in keywords):
                    if pd.api.types.is_numeric_dtype(df[col]) or self._is_numeric_column(df[col]):
                        found_columns[category].append(col)
        
        return found_columns
    
    def _is_numeric_column(self, series: pd.Series) -> bool:
        """Check if series contains numeric data (handling text numbers)"""
        try:
            # Try to convert to numeric, ignoring errors
            pd.to_numeric(series, errors='coerce')
            return True
        except:
            return False
    
    def _analyze_ikpa_sheet(self, df: pd.DataFrame, ikpa_columns: List[str], satker_columns: List[str]) -> Dict[str, Any]:
        """Analyze IKPA data in a sheet"""
        analysis = {
            'total_records': len(df),
            'ikpa_columns': ikpa_columns,
            'satker_columns': satker_columns,
            'statistics': {},
            'top_performers': [],
            'low_performers': []
        }
        
        # Analyze each IKPA column
        for col in ikpa_columns:
            # Convert to numeric if needed
            numeric_series = pd.to_numeric(df[col], errors='coerce')
            
            # Calculate statistics
            stats = {
                'mean': float(numeric_series.mean()),
                'median': float(numeric_series.median()),
                'std': float(numeric_series.std()),
                'min': float(numeric_series.min()),
                'max': float(numeric_series.max()),
                'count': int(numeric_series.count())
            }
            
            analysis['statistics'][col] = stats
            
            # Find top and low performers
            if satker_columns:
                satker_col = satker_columns[0]  # Use first satker column
                
                # Top performers
                top_indices = numeric_series.nlargest(5).index
                top_performers = []
                for idx in top_indices:
                    if pd.notna(numeric_series.iloc[idx]):
                        top_performers.append({
                            'satker': str(df.iloc[idx][satker_col]),
                            'value': float(numeric_series.iloc[idx]),
                            'rank': len(top_performers) + 1
                        })
                
                # Low performers
                low_indices = numeric_series.nsmallest(5).index
                low_performers = []
                for idx in low_indices:
                    if pd.notna(numeric_series.iloc[idx]):
                        low_performers.append({
                            'satker': str(df.iloc[idx][satker_col]),
                            'value': float(numeric_series.iloc[idx]),
                            'rank': len(low_performers) + 1
                        })
                
                analysis['top_performers'] = top_performers
                analysis['low_performers'] = low_performers
        
        return analysis
    
    def _analyze_budget_sheet(self, df: pd.DataFrame, budget_columns: Dict[str, List[str]]) -> Dict[str, Any]:
        """Analyze budget data in a sheet"""
        analysis = {
            'total_records': len(df),
            'budget_columns': budget_columns,
            'statistics': {},
            'realization_analysis': {}
        }
        
        # Analyze each budget category
        for category, columns in budget_columns.items():
            if columns:
                col = columns[0]  # Use first column found
                numeric_series = pd.to_numeric(df[col], errors='coerce')
                
                stats = {
                    'total': float(numeric_series.sum()),
                    'mean': float(numeric_series.mean()),
                    'median': float(numeric_series.median()),
                    'count': int(numeric_series.count())
                }
                
                analysis['statistics'][category] = stats
        
        # Calculate realization percentage if both pagu and realisasi exist
        if budget_columns.get('pagu') and budget_columns.get('realisasi'):
            pagu_col = budget_columns['pagu'][0]
            realisasi_col = budget_columns['realisasi'][0]
            
            pagu_series = pd.to_numeric(df[pagu_col], errors='coerce')
            realisasi_series = pd.to_numeric(df[realisasi_col], errors='coerce')
            
            # Calculate realization percentage
            realization_pct = (realisasi_series / pagu_series * 100).fillna(0)
            
            analysis['realization_analysis'] = {
                'average_realization': float(realization_pct.mean()),
                'total_pagu': float(pagu_series.sum()),
                'total_realization': float(realisasi_series.sum()),
                'overall_percentage': float((realisasi_series.sum() / pagu_series.sum()) * 100)
            }
        
        return analysis
    
    def _generate_ikpa_summary(self, ikpa_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary of IKPA analysis"""
        if not ikpa_analysis:
            return {}
        
        all_top_performers = []
        all_statistics = []
        
        for sheet_name, analysis in ikpa_analysis.items():
            if 'top_performers' in analysis:
                all_top_performers.extend(analysis['top_performers'])
            
            for col, stats in analysis.get('statistics', {}).items():
                all_statistics.append({
                    'sheet': sheet_name,
                    'column': col,
                    'max_value': stats['max'],
                    'mean_value': stats['mean']
                })
        
        # Find overall best performer
        best_performer = None
        if all_top_performers:
            best_performer = max(all_top_performers, key=lambda x: x['value'])
        
        # Find highest average IKPA
        best_sheet = None
        if all_statistics:
            best_sheet = max(all_statistics, key=lambda x: x['max_value'])
        
        return {
            'best_performer': best_performer,
            'best_sheet': best_sheet,
            'total_sheets_analyzed': len(ikpa_analysis),
            'has_performance_data': len(all_top_performers) > 0
        }
    
    def _generate_budget_summary(self, budget_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary of budget analysis"""
        if not budget_analysis:
            return {}
        
        total_pagu = 0
        total_realization = 0
        realization_rates = []
        
        for sheet_name, analysis in budget_analysis.items():
            if 'realization_analysis' in analysis:
                ra = analysis['realization_analysis']
                total_pagu += ra.get('total_pagu', 0)
                total_realization += ra.get('total_realization', 0)
                realization_rates.append(ra.get('overall_percentage', 0))
        
        summary = {
            'total_pagu': total_pagu,
            'total_realization': total_realization,
            'overall_realization_rate': (total_realization / total_pagu * 100) if total_pagu > 0 else 0,
            'average_realization_rate': sum(realization_rates) / len(realization_rates) if realization_rates else 0,
            'sheets_analyzed': len(budget_analysis)
        }
        
        return summary
    
    def analyze_file(self, file_path: Union[str, Path]) -> str:
        """Main method to analyze any Excel file and return human-readable results"""
        try:
            file_name = Path(file_path).name.lower()
            
            # Determine analysis type based on filename
            if 'ikpa' in file_name or 'indikator' in file_name:
                result = self.analyze_ikpa_data(file_path)
                return self._format_ikpa_results(result)
            elif 'pagu' in file_name or 'realisasi' in file_name or 'belanja' in file_name:
                result = self.analyze_budget_realization(file_path)
                return self._format_budget_results(result)
            else:
                # Try both analyses
                ikpa_result = self.analyze_ikpa_data(file_path)
                budget_result = self.analyze_budget_realization(file_path)
                
                formatted_results = []
                if ikpa_result.get('ikpa_analysis'):
                    formatted_results.append(self._format_ikpa_results(ikpa_result))
                if budget_result.get('budget_analysis'):
                    formatted_results.append(self._format_budget_results(budget_result))
                
                return "\n\n".join(formatted_results) if formatted_results else "Tidak dapat mengidentifikasi jenis data dalam file ini."
                
        except Exception as e:
            logger.error(f"Error analyzing file: {e}")
            return f"Terjadi error saat menganalisis file: {str(e)}"
    
    def _format_ikpa_results(self, result: Dict[str, Any]) -> str:
        """Format IKPA analysis results for human reading"""
        if 'error' in result:
            return f"Error menganalisis IKPA: {result['error']}"
        
        formatted = f"📊 Analisis IKPA - {result['file_name']}\n"
        formatted += f"📅 Tanggal Analisis: {result['analysis_date'][:10]}\n\n"
        
        summary = result.get('summary', {})
        if summary.get('best_performer'):
            bp = summary['best_performer']
            formatted += f"🏆 IKPA TERTINGGI:\n"
            formatted += f"   Satker: {bp['satker']}\n"
            formatted += f"   Nilai: {bp['value']:.2f}\n\n"
        
        # Add statistics for each sheet
        for sheet_name, analysis in result.get('ikpa_analysis', {}).items():
            formatted += f"📋 Sheet: {sheet_name}\n"
            formatted += f"   Total Record: {analysis['total_records']}\n"
            
            for col, stats in analysis.get('statistics', {}).items():
                formatted += f"\n   📈 {col}:\n"
                formatted += f"      Tertinggi: {stats['max']:.2f}\n"
                formatted += f"      Terendah: {stats['min']:.2f}\n"
                formatted += f"      Rata-rata: {stats['mean']:.2f}\n"
            
            # Top 3 performers
            if analysis.get('top_performers'):
                formatted += f"\n   🥇 Top 3 Performer:\n"
                for i, perf in enumerate(analysis['top_performers'][:3]):
                    formatted += f"      {i+1}. {perf['satker']}: {perf['value']:.2f}\n"
        
        return formatted
    
    def _format_budget_results(self, result: Dict[str, Any]) -> str:
        """Format budget analysis results for human reading"""
        if 'error' in result:
            return f"Error menganalisis anggaran: {result['error']}"
        
        formatted = f"💰 Analisis Anggaran - {result['file_name']}\n"
        formatted += f"📅 Tanggal Analisis: {result['analysis_date'][:10]}\n\n"
        
        summary = result.get('summary', {})
        if summary:
            formatted += f"💼 RINGKASAN ANGGARAN:\n"
            if summary.get('total_pagu'):
                formatted += f"   Total Pagu: Rp {summary['total_pagu']:,.0f}\n"
                formatted += f"   Total Realisasi: Rp {summary['total_realization']:,.0f}\n"
                formatted += f"   Persentase Realisasi: {summary['overall_realization_rate']:.2f}%\n\n"
        
        # Add analysis for each sheet
        for sheet_name, analysis in result.get('budget_analysis', {}).items():
            formatted += f"📋 Sheet: {sheet_name}\n"
            formatted += f"   Total Record: {analysis['total_records']}\n"
            
            if analysis.get('realization_analysis'):
                ra = analysis['realization_analysis']
                formatted += f"\n   📊 Realisasi Anggaran:\n"
                formatted += f"      Total Pagu: Rp {ra['total_pagu']:,.0f}\n"
                formatted += f"      Total Realisasi: Rp {ra['total_realization']:,.0f}\n"
                formatted += f"      Persentase: {ra['overall_percentage']:.2f}%\n"
        
        return formatted


# Test function
def test_excel_analyzer():
    """Test Excel analyzer functionality"""
    analyzer = ExcelAnalyzer()
    
    # Test with sample files from devfile directory
    test_files = [
        "INDIKATOR PELAKSANAAN ANGGARAN 2025.xlsx",
        "PAGU DAN REALISASI BELANJA PER BAGIAN ANGGARAN 11 Juli 2025.xlsx"
    ]
    
    for file_name in test_files:
        print(f"\n--- Testing {file_name} ---")
        if analyzer.file_exists(file_name):
            result = analyzer.analyze_file(file_name)
            print(result)
        else:
            print(f"File not found: {file_name}")


if __name__ == "__main__":
    test_excel_analyzer()
