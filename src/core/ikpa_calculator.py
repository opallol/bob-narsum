"""
IKPA Calculator
Specialized module for IKPA (Indikator Kinerja Pelaksanaan Anggaran) calculations
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from loguru import logger
from datetime import datetime


class IKPACalculator:
    """
    IKPA (Indikator Kinerja Pelaksanaan Anggaran) Calculator
    Handles IKPA calculations, analysis, and performance assessment
    """
    
    def __init__(self):
        # IKPA calculation parameters
        self.ikpa_weights = {
            'realization_rate': 0.4,  # 40% - Tingkat realisasi anggaran
            'absorption_rate': 0.3,   # 30% - Tingkat penyerapan anggaran
            'efficiency_rate': 0.2,   # 20% - Efisiensi pelaksanaan
            'timeliness': 0.1        # 10% - Ketepatan waktu
        }
        
        # Performance thresholds
        self.performance_thresholds = {
            'sangat_baik': 80,
            'baik': 70,
            'cukup': 60,
            'kurang': 50,
            'sangat_kurang': 0
        }
    
    def calculate_basic_ikpa(self, pagu: float, realisasi: float, 
                           target_percentage: float = 90.0) -> Dict[str, Any]:
        """
        Calculate basic IKPA based on realization vs pagu
        
        Args:
            pagu: Budget allocation (Pagu Anggaran)
            realisasi: Budget realization (Realisasi Anggaran)
            target_percentage: Target realization percentage
            
        Returns:
            Dict containing IKPA calculation results
        """
        try:
            if pagu <= 0:
                return {'error': 'Pagu must be greater than 0'}
            
            # Calculate realization percentage
            realization_percentage = (realisasi / pagu) * 100
            
            # Basic IKPA calculation (simplified)
            # IKPA = min(100, (realization_percentage / target_percentage) * 100)
            ikpa_score = min(100, (realization_percentage / target_percentage) * 100)
            
            # Performance category
            performance_category = self._get_performance_category(ikpa_score)
            
            result = {
                'pagu': float(pagu),
                'realisasi': float(realisasi),
                'realization_percentage': float(realization_percentage),
                'target_percentage': float(target_percentage),
                'ikpa_score': float(ikpa_score),
                'performance_category': performance_category,
                'calculation_method': 'basic',
                'calculation_date': datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error calculating basic IKPA: {e}")
            return {'error': str(e)}
    
    def calculate_weighted_ikpa(self, components: Dict[str, float]) -> Dict[str, Any]:
        """
        Calculate weighted IKPA based on multiple components
        
        Args:
            components: Dictionary with component values
                - realization_rate: Realization percentage (0-100)
                - absorption_rate: Absorption rate (0-100)
                - efficiency_rate: Efficiency score (0-100)
                - timeliness: Timeliness score (0-100)
                
        Returns:
            Dict containing weighted IKPA calculation
        """
        try:
            # Validate components
            required_components = set(self.ikpa_weights.keys())
            provided_components = set(components.keys())
            
            if not required_components.issubset(provided_components):
                missing = required_components - provided_components
                return {'error': f'Missing components: {missing}'}
            
            # Calculate weighted IKPA
            weighted_score = 0
            component_details = {}
            
            for component, weight in self.ikpa_weights.items():
                value = components[component]
                weighted_value = value * weight
                weighted_score += weighted_value
                
                component_details[component] = {
                    'value': float(value),
                    'weight': float(weight),
                    'weighted_value': float(weighted_value),
                    'percentage_contribution': float(weight * 100)
                }
            
            # Performance category
            performance_category = self._get_performance_category(weighted_score)
            
            result = {
                'ikpa_score': float(weighted_score),
                'performance_category': performance_category,
                'components': component_details,
                'calculation_method': 'weighted',
                'calculation_date': datetime.now().isoformat(),
                'weights_used': dict(self.ikpa_weights)
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error calculating weighted IKPA: {e}")
            return {'error': str(e)}
    
    def calculate_ikpa_for_dataframe(self, df: pd.DataFrame, 
                                   columns: Dict[str, str]) -> pd.DataFrame:
        """
        Calculate IKPA for all rows in a DataFrame
        
        Args:
            df: DataFrame containing budget data
            columns: Dictionary mapping column purposes to actual column names
                - 'pagu': Pagu column name
                - 'realisasi': Realisasi column name
                - 'satker': Satker column name (optional)
                
        Returns:
            DataFrame with IKPA calculations added
        """
        try:
            df_result = df.copy()
            
            # Validate required columns
            required_cols = ['pagu', 'realisasi']
            for req_col in required_cols:
                if req_col not in columns or columns[req_col] not in df.columns:
                    raise ValueError(f"Required column '{req_col}' not found")
            
            pagu_col = columns['pagu']
            realisasi_col = columns['realisasi']
            
            # Convert to numeric
            df_result[pagu_col] = pd.to_numeric(df_result[pagu_col], errors='coerce')
            df_result[realisasi_col] = pd.to_numeric(df_result[realisasi_col], errors='coerce')
            
            # Calculate IKPA for each row
            ikpa_scores = []
            realization_percentages = []
            performance_categories = []
            
            for _, row in df_result.iterrows():
                pagu = row[pagu_col]
                realisasi = row[realisasi_col]
                
                if pd.isna(pagu) or pd.isna(realisasi) or pagu <= 0:
                    ikpa_scores.append(np.nan)
                    realization_percentages.append(np.nan)
                    performance_categories.append('Data Tidak Valid')
                else:
                    ikpa_result = self.calculate_basic_ikpa(pagu, realisasi)
                    if 'error' not in ikpa_result:
                        ikpa_scores.append(ikpa_result['ikpa_score'])
                        realization_percentages.append(ikpa_result['realization_percentage'])
                        performance_categories.append(ikpa_result['performance_category'])
                    else:
                        ikpa_scores.append(np.nan)
                        realization_percentages.append(np.nan)
                        performance_categories.append('Error')
            
            # Add calculated columns
            df_result['IKPA_Score'] = ikpa_scores
            df_result['Realization_Percentage'] = realization_percentages
            df_result['Performance_Category'] = performance_categories
            
            return df_result
            
        except Exception as e:
            logger.error(f"Error calculating IKPA for DataFrame: {e}")
            return df
    
    def analyze_ikpa_trends(self, df_list: List[pd.DataFrame], 
                          date_columns: List[str],
                          ikpa_column: str = 'IKPA_Score',
                          satker_column: str = None) -> Dict[str, Any]:
        """
        Analyze IKPA trends across multiple time periods
        
        Args:
            df_list: List of DataFrames for different periods
            date_columns: List of date/period identifiers for each DataFrame
            ikpa_column: Column name containing IKPA scores
            satker_column: Column name for satker identification
            
        Returns:
            Dictionary containing trend analysis
        """
        try:
            if len(df_list) != len(date_columns):
                return {'error': 'Number of DataFrames must match number of date columns'}
            
            trend_analysis = {
                'periods_analyzed': date_columns,
                'overall_trends': {},
                'satker_trends': {},
                'performance_changes': [],
                'analysis_date': datetime.now().isoformat()
            }
            
            # Overall trend analysis
            period_averages = []
            period_medians = []
            period_counts = []
            
            for i, (df, period) in enumerate(zip(df_list, date_columns)):
                if ikpa_column in df.columns:
                    ikpa_values = pd.to_numeric(df[ikpa_column], errors='coerce').dropna()
                    
                    avg_ikpa = ikpa_values.mean()
                    median_ikpa = ikpa_values.median()
                    count_records = len(ikpa_values)
                    
                    period_averages.append(avg_ikpa)
                    period_medians.append(median_ikpa)
                    period_counts.append(count_records)
                    
                    trend_analysis['overall_trends'][period] = {
                        'average_ikpa': float(avg_ikpa),
                        'median_ikpa': float(median_ikpa),
                        'record_count': int(count_records),
                        'performance_distribution': self._analyze_performance_distribution(ikpa_values)
                    }
            
            # Calculate period-over-period changes
            if len(period_averages) > 1:
                for i in range(1, len(period_averages)):
                    prev_avg = period_averages[i-1]
                    curr_avg = period_averages[i]
                    change = curr_avg - prev_avg
                    change_pct = (change / prev_avg) * 100 if prev_avg != 0 else 0
                    
                    trend_analysis['performance_changes'].append({
                        'from_period': date_columns[i-1],
                        'to_period': date_columns[i],
                        'average_change': float(change),
                        'percentage_change': float(change_pct),
                        'trend_direction': 'improvement' if change > 0 else 'decline' if change < 0 else 'stable'
                    })
            
            # Satker-level trend analysis
            if satker_column:
                trend_analysis['satker_trends'] = self._analyze_satker_trends(
                    df_list, date_columns, ikpa_column, satker_column
                )
            
            return trend_analysis
            
        except Exception as e:
            logger.error(f"Error analyzing IKPA trends: {e}")
            return {'error': str(e)}
    
    def _get_performance_category(self, ikpa_score: float) -> str:
        """Get performance category based on IKPA score"""
        if ikpa_score >= self.performance_thresholds['sangat_baik']:
            return 'Sangat Baik'
        elif ikpa_score >= self.performance_thresholds['baik']:
            return 'Baik'
        elif ikpa_score >= self.performance_thresholds['cukup']:
            return 'Cukup'
        elif ikpa_score >= self.performance_thresholds['kurang']:
            return 'Kurang'
        else:
            return 'Sangat Kurang'
    
    def _analyze_performance_distribution(self, ikpa_values: pd.Series) -> Dict[str, Any]:
        """Analyze distribution of IKPA performance"""
        distribution = {}
        total_count = len(ikpa_values)
        
        for category, threshold in self.performance_thresholds.items():
            if category == 'sangat_kurang':
                count = (ikpa_values < self.performance_thresholds['kurang']).sum()
            elif category == 'kurang':
                count = ((ikpa_values >= threshold) & 
                        (ikpa_values < self.performance_thresholds['cukup'])).sum()
            elif category == 'cukup':
                count = ((ikpa_values >= threshold) & 
                        (ikpa_values < self.performance_thresholds['baik'])).sum()
            elif category == 'baik':
                count = ((ikpa_values >= threshold) & 
                        (ikpa_values < self.performance_thresholds['sangat_baik'])).sum()
            else:  # sangat_baik
                count = (ikpa_values >= threshold).sum()
            
            distribution[category] = {
                'count': int(count),
                'percentage': float((count / total_count) * 100) if total_count > 0 else 0
            }
        
        return distribution
    
    def _analyze_satker_trends(self, df_list: List[pd.DataFrame], 
                             date_columns: List[str],
                             ikpa_column: str, satker_column: str) -> Dict[str, Any]:
        """Analyze trends for individual satkers"""
        satker_trends = {}
        
        # Get all unique satkers across periods
        all_satkers = set()
        for df in df_list:
            if satker_column in df.columns:
                all_satkers.update(df[satker_column].unique())
        
        # Analyze each satker
        for satker in all_satkers:
            satker_data = []
            
            for i, (df, period) in enumerate(zip(df_list, date_columns)):
                if satker_column in df.columns and ikpa_column in df.columns:
                    satker_rows = df[df[satker_column] == satker]
                    
                    if not satker_rows.empty:
                        ikpa_values = pd.to_numeric(satker_rows[ikpa_column], errors='coerce').dropna()
                        if not ikpa_values.empty:
                            avg_ikpa = ikpa_values.mean()
                            satker_data.append({
                                'period': period,
                                'ikpa_score': float(avg_ikpa),
                                'performance_category': self._get_performance_category(avg_ikpa)
                            })
            
            if len(satker_data) >= 2:
                # Calculate trend
                first_score = satker_data[0]['ikpa_score']
                last_score = satker_data[-1]['ikpa_score']
                total_change = last_score - first_score
                
                satker_trends[str(satker)] = {
                    'periods_data': satker_data,
                    'total_change': float(total_change),
                    'trend_direction': 'improvement' if total_change > 0 else 'decline' if total_change < 0 else 'stable',
                    'consistency': self._calculate_consistency(satker_data)
                }
        
        return satker_trends
    
    def _calculate_consistency(self, period_data: List[Dict]) -> str:
        """Calculate performance consistency for a satker"""
        if len(period_data) < 3:
            return 'insufficient_data'
        
        scores = [data['ikpa_score'] for data in period_data]
        std_dev = np.std(scores)
        mean_score = np.mean(scores)
        
        coefficient_of_variation = (std_dev / mean_score) * 100 if mean_score != 0 else 0
        
        if coefficient_of_variation < 10:
            return 'sangat_konsisten'
        elif coefficient_of_variation < 20:
            return 'konsisten'
        elif coefficient_of_variation < 30:
            return 'cukup_konsisten'
        else:
            return 'tidak_konsisten'
    
    def generate_ikpa_report(self, analysis_results: Dict[str, Any]) -> str:
        """Generate human-readable IKPA report"""
        try:
            report_lines = []
            report_lines.append("📊 LAPORAN ANALISIS IKPA")
            report_lines.append("=" * 50)
            report_lines.append(f"🕒 Tanggal Analisis: {datetime.now().strftime('%d %B %Y, %H:%M')}")
            report_lines.append("")
            
            # Overall trends section
            if 'overall_trends' in analysis_results:
                report_lines.append("📈 TREN KINERJA KESELURUHAN")
                report_lines.append("-" * 30)
                
                for period, data in analysis_results['overall_trends'].items():
                    avg_ikpa = data['average_ikpa']
                    record_count = data['record_count']
                    
                    report_lines.append(f"Periode {period}:")
                    report_lines.append(f"  • Rata-rata IKPA: {avg_ikpa:.2f}")
                    report_lines.append(f"  • Jumlah Satker: {record_count}")
                    report_lines.append(f"  • Kategori: {self._get_performance_category(avg_ikpa)}")
                    report_lines.append("")
            
            # Performance changes
            if 'performance_changes' in analysis_results:
                report_lines.append("🔄 PERUBAHAN KINERJA")
                report_lines.append("-" * 20)
                
                for change in analysis_results['performance_changes']:
                    direction_icon = "📈" if change['trend_direction'] == 'improvement' else "📉" if change['trend_direction'] == 'decline' else "➡️"
                    
                    report_lines.append(f"{direction_icon} {change['from_period']} → {change['to_period']}:")
                    report_lines.append(f"  • Perubahan: {change['average_change']:+.2f} poin ({change['percentage_change']:+.2f}%)")
                    report_lines.append(f"  • Tren: {change['trend_direction'].title()}")
                    report_lines.append("")
            
            # Top performing satkers
            if 'satker_trends' in analysis_results:
                report_lines.append("🏆 SATKER DENGAN TREN TERBAIK")
                report_lines.append("-" * 30)
                
                # Sort satkers by total change
                sorted_satkers = sorted(
                    analysis_results['satker_trends'].items(),
                    key=lambda x: x[1]['total_change'],
                    reverse=True
                )
                
                for i, (satker, data) in enumerate(sorted_satkers[:5]):
                    report_lines.append(f"{i+1}. {satker}")
                    report_lines.append(f"   Perubahan: {data['total_change']:+.2f} poin")
                    report_lines.append(f"   Tren: {data['trend_direction'].title()}")
                    report_lines.append(f"   Konsistensi: {data['consistency'].replace('_', ' ').title()}")
                    report_lines.append("")
            
            return "\n".join(report_lines)
            
        except Exception as e:
            logger.error(f"Error generating IKPA report: {e}")
            return f"Error dalam pembuatan laporan: {str(e)}"


# Test function
def test_ikpa_calculator():
    """Test IKPA calculator functionality"""
    calculator = IKPACalculator()
    
    # Test basic IKPA calculation
    print("=== Test Basic IKPA Calculation ===")
    result1 = calculator.calculate_basic_ikpa(1000000000, 750000000)
    print(f"IKPA Score: {result1.get('ikpa_score', 'Error'):.2f}")
    print(f"Category: {result1.get('performance_category', 'Error')}")
    print()
    
    # Test weighted IKPA calculation
    print("=== Test Weighted IKPA Calculation ===")
    components = {
        'realization_rate': 85.0,
        'absorption_rate': 80.0,
        'efficiency_rate': 75.0,
        'timeliness': 90.0
    }
    result2 = calculator.calculate_weighted_ikpa(components)
    print(f"Weighted IKPA Score: {result2.get('ikpa_score', 'Error'):.2f}")
    print(f"Category: {result2.get('performance_category', 'Error')}")
    print()
    
    # Test DataFrame calculation
    print("=== Test DataFrame IKPA Calculation ===")
    sample_data = pd.DataFrame({
        'Satker': ['BPS Toba', 'Dinas Pendidikan', 'Dinas Kesehatan'],
        'Pagu': [1000000000, 500000000, 750000000],
        'Realisasi': [750000000, 400000000, 600000000]
    })
    
    columns = {'pagu': 'Pagu', 'realisasi': 'Realisasi', 'satker': 'Satker'}
    result_df = calculator.calculate_ikpa_for_dataframe(sample_data, columns)
    print(result_df[['Satker', 'IKPA_Score', 'Performance_Category']])


if __name__ == "__main__":
    test_ikpa_calculator()
