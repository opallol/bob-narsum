"""
Budget Analytics Engine
Advanced analytics for budget data including IKPA calculations, trends, and insights
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from loguru import logger
from datetime import datetime, timedelta
import json
from .data_processor import DataProcessor


class BudgetAnalytics:
    def __init__(self):
        self.data_processor = DataProcessor()
        
    def calculate_ikpa_ranking(self, df: pd.DataFrame, ikpa_column: str, satker_column: str) -> List[Dict[str, Any]]:
        """Calculate IKPA ranking for satkers"""
        try:
            # Ensure columns exist
            if ikpa_column not in df.columns or satker_column not in df.columns:
                return []
            
            # Convert IKPA to numeric
            df_work = df.copy()
            df_work[ikpa_column] = pd.to_numeric(df_work[ikpa_column], errors='coerce')
            
            # Remove null values
            df_clean = df_work.dropna(subset=[ikpa_column, satker_column])
            
            if df_clean.empty:
                return []
            
            # Sort by IKPA value (descending)
            df_sorted = df_clean.sort_values(ikpa_column, ascending=False)
            
            # Create ranking
            ranking = []
            for i, (_, row) in enumerate(df_sorted.iterrows()):
                ranking.append({
                    'rank': i + 1,
                    'satker': str(row[satker_column]),
                    'ikpa_value': float(row[ikpa_column]),
                    'performance_category': self._categorize_ikpa_performance(row[ikpa_column])
                })
            
            return ranking
            
        except Exception as e:
            logger.error(f"Error calculating IKPA ranking: {e}")
            return []
    
    def _categorize_ikpa_performance(self, ikpa_value: float) -> str:
        """Categorize IKPA performance"""
        if ikpa_value >= 80:
            return "Sangat Baik"
        elif ikpa_value >= 70:
            return "Baik"
        elif ikpa_value >= 60:
            return "Cukup"
        elif ikpa_value >= 50:
            return "Kurang"
        else:
            return "Sangat Kurang"
    
    def analyze_budget_performance(self, df: pd.DataFrame, pagu_column: str, realisasi_column: str, 
                                 satker_column: str = None) -> Dict[str, Any]:
        """Analyze budget performance metrics"""
        try:
            # Ensure columns exist and are numeric
            df_work = df.copy()
            df_work[pagu_column] = pd.to_numeric(df_work[pagu_column], errors='coerce')
            df_work[realisasi_column] = pd.to_numeric(df_work[realisasi_column], errors='coerce')
            
            # Remove null values
            df_clean = df_work.dropna(subset=[pagu_column, realisasi_column])
            
            if df_clean.empty:
                return {'error': 'No valid budget data found'}
            
            # Calculate realization percentage
            df_clean['realization_pct'] = (df_clean[realisasi_column] / df_clean[pagu_column]) * 100
            
            # Overall statistics
            total_pagu = df_clean[pagu_column].sum()
            total_realisasi = df_clean[realisasi_column].sum()
            overall_realization = (total_realisasi / total_pagu) * 100
            
            analysis = {
                'total_records': len(df_clean),
                'total_pagu': float(total_pagu),
                'total_realisasi': float(total_realisasi),
                'overall_realization_percentage': float(overall_realization),
                'average_realization_percentage': float(df_clean['realization_pct'].mean()),
                'median_realization_percentage': float(df_clean['realization_pct'].median()),
                'std_realization_percentage': float(df_clean['realization_pct'].std()),
                'performance_distribution': self._analyze_performance_distribution(df_clean['realization_pct']),
                'outliers': self._find_budget_outliers(df_clean, 'realization_pct')
            }
            
            # Per-satker analysis if satker column provided
            if satker_column and satker_column in df_clean.columns:
                analysis['per_satker'] = self._analyze_per_satker_performance(
                    df_clean, pagu_column, realisasi_column, satker_column
                )
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing budget performance: {e}")
            return {'error': str(e)}
    
    def _analyze_performance_distribution(self, realization_pct: pd.Series) -> Dict[str, Any]:
        """Analyze distribution of budget performance"""
        categories = {
            'excellent': (realization_pct >= 90).sum(),  # >= 90%
            'good': ((realization_pct >= 80) & (realization_pct < 90)).sum(),  # 80-89%
            'satisfactory': ((realization_pct >= 70) & (realization_pct < 80)).sum(),  # 70-79%
            'needs_improvement': ((realization_pct >= 50) & (realization_pct < 70)).sum(),  # 50-69%
            'poor': (realization_pct < 50).sum()  # < 50%
        }
        
        total = len(realization_pct)
        distribution = {}
        
        for category, count in categories.items():
            distribution[category] = {
                'count': int(count),
                'percentage': float((count / total) * 100) if total > 0 else 0
            }
        
        return distribution
    
    def _find_budget_outliers(self, df: pd.DataFrame, column: str) -> Dict[str, List[Dict]]:
        """Find outliers in budget performance"""
        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = {
            'high_performers': [],
            'low_performers': []
        }
        
        # High performers (above upper bound)
        high_outliers = df[df[column] > upper_bound]
        for _, row in high_outliers.iterrows():
            outliers['high_performers'].append({
                'index': int(row.name),
                'value': float(row[column])
            })
        
        # Low performers (below lower bound)
        low_outliers = df[df[column] < lower_bound]
        for _, row in low_outliers.iterrows():
            outliers['low_performers'].append({
                'index': int(row.name),
                'value': float(row[column])
            })
        
        return outliers
    
    def _analyze_per_satker_performance(self, df: pd.DataFrame, pagu_col: str, 
                                      realisasi_col: str, satker_col: str) -> Dict[str, Any]:
        """Analyze performance per satker"""
        satker_analysis = {}
        
        for satker in df[satker_col].unique():
            satker_data = df[df[satker_col] == satker]
            
            if not satker_data.empty:
                total_pagu = satker_data[pagu_col].sum()
                total_realisasi = satker_data[realisasi_col].sum()
                realization_pct = (total_realisasi / total_pagu) * 100 if total_pagu > 0 else 0
                
                satker_analysis[str(satker)] = {
                    'total_pagu': float(total_pagu),
                    'total_realisasi': float(total_realisasi),
                    'realization_percentage': float(realization_pct),
                    'performance_category': self._categorize_budget_performance(realization_pct),
                    'record_count': len(satker_data)
                }
        
        return satker_analysis
    
    def _categorize_budget_performance(self, realization_pct: float) -> str:
        """Categorize budget performance"""
        if realization_pct >= 90:
            return "Sangat Baik"
        elif realization_pct >= 80:
            return "Baik"
        elif realization_pct >= 70:
            return "Cukup"
        elif realization_pct >= 50:
            return "Kurang"
        else:
            return "Sangat Kurang"
    
    def compare_periods(self, df_current: pd.DataFrame, df_previous: pd.DataFrame,
                       value_column: str, identifier_column: str) -> Dict[str, Any]:
        """Compare performance between two periods"""
        try:
            comparison = {
                'period_comparison': {},
                'improved_entities': [],
                'declined_entities': [],
                'new_entities': [],
                'removed_entities': []
            }
            
            # Prepare data
            current_data = df_current.set_index(identifier_column)[value_column]
            previous_data = df_previous.set_index(identifier_column)[value_column]
            
            # Convert to numeric
            current_data = pd.to_numeric(current_data, errors='coerce')
            previous_data = pd.to_numeric(previous_data, errors='coerce')
            
            # Overall comparison
            comparison['period_comparison'] = {
                'current_period': {
                    'count': len(current_data.dropna()),
                    'mean': float(current_data.mean()),
                    'total': float(current_data.sum())
                },
                'previous_period': {
                    'count': len(previous_data.dropna()),
                    'mean': float(previous_data.mean()),
                    'total': float(previous_data.sum())
                }
            }
            
            # Calculate changes
            change_mean = current_data.mean() - previous_data.mean()
            change_total = current_data.sum() - previous_data.sum()
            
            comparison['period_comparison']['changes'] = {
                'mean_change': float(change_mean),
                'mean_change_percentage': float((change_mean / previous_data.mean()) * 100) if previous_data.mean() != 0 else 0,
                'total_change': float(change_total),
                'total_change_percentage': float((change_total / previous_data.sum()) * 100) if previous_data.sum() != 0 else 0
            }
            
            # Entity-level comparison
            common_entities = set(current_data.index) & set(previous_data.index)
            
            for entity in common_entities:
                if pd.notna(current_data[entity]) and pd.notna(previous_data[entity]):
                    current_val = current_data[entity]
                    previous_val = previous_data[entity]
                    change = current_val - previous_val
                    change_pct = (change / previous_val) * 100 if previous_val != 0 else 0
                    
                    entity_data = {
                        'entity': str(entity),
                        'current_value': float(current_val),
                        'previous_value': float(previous_val),
                        'change': float(change),
                        'change_percentage': float(change_pct)
                    }
                    
                    if change > 0:
                        comparison['improved_entities'].append(entity_data)
                    elif change < 0:
                        comparison['declined_entities'].append(entity_data)
            
            # Sort by change magnitude
            comparison['improved_entities'].sort(key=lambda x: x['change'], reverse=True)
            comparison['declined_entities'].sort(key=lambda x: x['change'])
            
            # New and removed entities
            comparison['new_entities'] = [str(e) for e in set(current_data.index) - set(previous_data.index)]
            comparison['removed_entities'] = [str(e) for e in set(previous_data.index) - set(current_data.index)]
            
            return comparison
            
        except Exception as e:
            logger.error(f"Error comparing periods: {e}")
            return {'error': str(e)}
    
    def generate_insights(self, analysis_results: Dict[str, Any]) -> List[str]:
        """Generate human-readable insights from analysis results"""
        insights = []
        
        try:
            # IKPA insights
            if 'ikpa_ranking' in analysis_results:
                ranking = analysis_results['ikpa_ranking']
                if ranking:
                    best_performer = ranking[0]
                    insights.append(
                        f"🏆 Satker dengan IKPA tertinggi adalah {best_performer['satker']} "
                        f"dengan nilai {best_performer['ikpa_value']:.2f} ({best_performer['performance_category']})"
                    )
                    
                    if len(ranking) >= 5:
                        top_5_avg = sum(r['ikpa_value'] for r in ranking[:5]) / 5
                        insights.append(f"📊 Rata-rata IKPA top 5 satker: {top_5_avg:.2f}")
            
            # Budget performance insights
            if 'budget_performance' in analysis_results:
                bp = analysis_results['budget_performance']
                if not bp.get('error'):
                    insights.append(
                        f"💰 Realisasi anggaran keseluruhan: {bp['overall_realization_percentage']:.2f}% "
                        f"(Rp {bp['total_realisasi']:,.0f} dari Rp {bp['total_pagu']:,.0f})"
                    )
                    
                    dist = bp.get('performance_distribution', {})
                    if dist:
                        excellent_pct = dist.get('excellent', {}).get('percentage', 0)
                        poor_pct = dist.get('poor', {}).get('percentage', 0)
                        
                        insights.append(
                            f"📈 {excellent_pct:.1f}% satker memiliki realisasi sangat baik (≥90%), "
                            f"sementara {poor_pct:.1f}% masih perlu perbaikan (<50%)"
                        )
            
            # Period comparison insights
            if 'period_comparison' in analysis_results:
                pc = analysis_results['period_comparison']
                if not pc.get('error'):
                    changes = pc.get('changes', {})
                    mean_change_pct = changes.get('mean_change_percentage', 0)
                    
                    if mean_change_pct > 0:
                        insights.append(f"📈 Terjadi peningkatan rata-rata sebesar {mean_change_pct:.2f}% dibanding periode sebelumnya")
                    elif mean_change_pct < 0:
                        insights.append(f"📉 Terjadi penurunan rata-rata sebesar {abs(mean_change_pct):.2f}% dibanding periode sebelumnya")
                    
                    improved_count = len(pc.get('improved_entities', []))
                    declined_count = len(pc.get('declined_entities', []))
                    
                    insights.append(f"🔄 {improved_count} satker mengalami peningkatan, {declined_count} mengalami penurunan")
            
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            insights.append("❌ Terjadi error saat menghasilkan insight")
        
        return insights
    
    def comprehensive_analysis(self, dfs: Dict[str, pd.DataFrame], 
                             column_mappings: Dict[str, Dict[str, List[str]]]) -> Dict[str, Any]:
        """Perform comprehensive analysis on multiple dataframes"""
        results = {
            'analysis_timestamp': datetime.now().isoformat(),
            'files_analyzed': list(dfs.keys()),
            'ikpa_analysis': {},
            'budget_analysis': {},
            'comparative_analysis': {},
            'insights': [],
            'summary': {}
        }
        
        try:
            # Process each file
            for file_name, df in dfs.items():
                column_map = column_mappings.get(file_name, {})
                
                # IKPA Analysis
                ikpa_cols = column_map.get('ikpa', [])
                satker_cols = column_map.get('satker', [])
                
                if ikpa_cols and satker_cols:
                    ranking = self.calculate_ikpa_ranking(df, ikpa_cols[0], satker_cols[0])
                    if ranking:
                        results['ikpa_analysis'][file_name] = {
                            'ranking': ranking[:10],  # Top 10
                            'total_satkers': len(ranking),
                            'average_ikpa': sum(r['ikpa_value'] for r in ranking) / len(ranking),
                            'performance_summary': self._summarize_ikpa_performance(ranking)
                        }
                
                # Budget Analysis
                pagu_cols = column_map.get('pagu', [])
                realisasi_cols = column_map.get('realisasi', [])
                
                if pagu_cols and realisasi_cols:
                    budget_perf = self.analyze_budget_performance(
                        df, pagu_cols[0], realisasi_cols[0], 
                        satker_cols[0] if satker_cols else None
                    )
                    if not budget_perf.get('error'):
                        results['budget_analysis'][file_name] = budget_perf
            
            # Generate insights
            results['insights'] = self.generate_insights(results)
            
            # Create summary
            results['summary'] = self._create_analysis_summary(results)
            
        except Exception as e:
            logger.error(f"Error in comprehensive analysis: {e}")
            results['error'] = str(e)
        
        return results
    
    def _summarize_ikpa_performance(self, ranking: List[Dict]) -> Dict[str, int]:
        """Summarize IKPA performance distribution"""
        summary = {
            'Sangat Baik': 0,
            'Baik': 0,
            'Cukup': 0,
            'Kurang': 0,
            'Sangat Kurang': 0
        }
        
        for entry in ranking:
            category = entry.get('performance_category', 'Unknown')
            if category in summary:
                summary[category] += 1
        
        return summary
    
    def _create_analysis_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Create high-level summary of analysis"""
        summary = {
            'total_files_processed': len(results['files_analyzed']),
            'has_ikpa_data': bool(results['ikpa_analysis']),
            'has_budget_data': bool(results['budget_analysis']),
            'key_findings': []
        }
        
        # Find best IKPA performer across all files
        best_ikpa = None
        for file_analysis in results['ikpa_analysis'].values():
            if file_analysis.get('ranking'):
                candidate = file_analysis['ranking'][0]
                if not best_ikpa or candidate['ikpa_value'] > best_ikpa['ikpa_value']:
                    best_ikpa = candidate
        
        if best_ikpa:
            summary['best_ikpa_performer'] = best_ikpa
            summary['key_findings'].append(f"IKPA tertinggi: {best_ikpa['satker']} ({best_ikpa['ikpa_value']:.2f})")
        
        # Find best budget performance
        best_budget_realization = 0
        for file_analysis in results['budget_analysis'].values():
            realization = file_analysis.get('overall_realization_percentage', 0)
            if realization > best_budget_realization:
                best_budget_realization = realization
        
        if best_budget_realization > 0:
            summary['best_budget_realization'] = best_budget_realization
            summary['key_findings'].append(f"Realisasi anggaran terbaik: {best_budget_realization:.2f}%")
        
        return summary


# Test function
def test_budget_analytics():
    """Test budget analytics functionality"""
    analytics = BudgetAnalytics()
    
    # Create sample data
    sample_data = pd.DataFrame({
        'Kode_Satker': ['636960', '636961', '636962', '636963'],
        'Nama_Satker': [
            'BADAN PUSAT STATISTIK KAB. TOBA SAMOSIR',
            'DINAS PENDIDIKAN KAB. TOBA',
            'KANTOR KESEHATAN KAB. TOBA',
            'DINAS PEKERJAAN UMUM KAB. TOBA'
        ],
        'Nilai_IKPA': [74.4, 65.2, 58.9, 82.1],
        'Pagu_Anggaran': [1000000000, 500000000, 750000000, 1200000000],
        'Realisasi': [740000000, 325000000, 590000000, 1080000000]
    })
    
    print("Sample Data:")
    print(sample_data)
    
    # Test IKPA ranking
    ranking = analytics.calculate_ikpa_ranking(sample_data, 'Nilai_IKPA', 'Nama_Satker')
    print("\nIKPA Ranking:")
    for rank in ranking:
        print(f"{rank['rank']}. {rank['satker']}: {rank['ikpa_value']:.2f} ({rank['performance_category']})")
    
    # Test budget performance analysis
    budget_analysis = analytics.analyze_budget_performance(
        sample_data, 'Pagu_Anggaran', 'Realisasi', 'Nama_Satker'
    )
    print(f"\nBudget Analysis:")
    print(f"Overall realization: {budget_analysis['overall_realization_percentage']:.2f}%")
    print(f"Performance distribution: {budget_analysis['performance_distribution']}")
    
    # Test comprehensive analysis
    dfs = {'sample_file': sample_data}
    column_mappings = {
        'sample_file': {
            'ikpa': ['Nilai_IKPA'],
            'satker': ['Nama_Satker'],
            'pagu': ['Pagu_Anggaran'],
            'realisasi': ['Realisasi']
        }
    }
    
    comprehensive = analytics.comprehensive_analysis(dfs, column_mappings)
    print(f"\nInsights:")
    for insight in comprehensive['insights']:
        print(f"- {insight}")


if __name__ == "__main__":
    test_budget_analytics()
