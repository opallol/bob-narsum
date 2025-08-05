"""
Data Processor
Handles data cleaning, transformation, and preparation for analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Union
from loguru import logger
import re
from datetime import datetime


class DataProcessor:
    def __init__(self):
        pass
    
    def clean_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and standardize column names"""
        try:
            # Create a copy to avoid modifying original
            df_clean = df.copy()
            
            # Clean column names
            new_columns = []
            for col in df_clean.columns:
                # Convert to string and handle special cases
                clean_name = str(col).strip()
                
                # Remove extra whitespace and special characters
                clean_name = re.sub(r'\s+', ' ', clean_name)
                clean_name = re.sub(r'[^\w\s]', '', clean_name)
                
                # Remove "Unnamed" columns indicators
                if 'Unnamed' in clean_name:
                    clean_name = f"Column_{len(new_columns)}"
                
                new_columns.append(clean_name)
            
            df_clean.columns = new_columns
            return df_clean
            
        except Exception as e:
            logger.error(f"Error cleaning column names: {e}")
            return df
    
    def detect_numeric_columns(self, df: pd.DataFrame) -> List[str]:
        """Detect columns that contain numeric data"""
        numeric_columns = []
        
        for col in df.columns:
            # Check if already numeric
            if pd.api.types.is_numeric_dtype(df[col]):
                numeric_columns.append(col)
                continue
            
            # Try to convert to numeric
            try:
                # Remove common non-numeric characters
                test_series = df[col].astype(str)
                test_series = test_series.str.replace(',', '')
                test_series = test_series.str.replace('.', '')
                test_series = test_series.str.replace(' ', '')
                test_series = test_series.str.replace('Rp', '')
                test_series = test_series.str.replace('%', '')
                
                # Try conversion
                pd.to_numeric(test_series, errors='raise')
                numeric_columns.append(col)
                
            except:
                # Check if majority of non-null values are numeric
                try:
                    non_null_series = df[col].dropna()
                    if len(non_null_series) > 0:
                        # Test conversion on sample
                        sample_size = min(100, len(non_null_series))
                        sample = non_null_series.sample(n=sample_size, random_state=42)
                        
                        numeric_count = 0
                        for val in sample:
                            try:
                                float(str(val).replace(',', '').replace(' ', ''))
                                numeric_count += 1
                            except:
                                pass
                        
                        # If majority are numeric, consider it a numeric column
                        if numeric_count / sample_size > 0.7:
                            numeric_columns.append(col)
                            
                except:
                    continue
        
        return numeric_columns
    
    def convert_to_numeric(self, df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
        """Convert specified columns to numeric format"""
        df_converted = df.copy()
        
        for col in columns:
            if col in df_converted.columns:
                try:
                    # Clean the column data
                    series = df_converted[col].astype(str)
                    
                    # Remove common formatting
                    series = series.str.replace(',', '')
                    series = series.str.replace(' ', '')
                    series = series.str.replace('Rp', '')
                    series = series.str.replace('%', '')
                    series = series.str.replace('(', '-')
                    series = series.str.replace(')', '')
                    
                    # Convert to numeric
                    df_converted[col] = pd.to_numeric(series, errors='coerce')
                    
                except Exception as e:
                    logger.warning(f"Could not convert column {col} to numeric: {e}")
        
        return df_converted
    
    def identify_key_columns(self, df: pd.DataFrame) -> Dict[str, List[str]]:
        """Identify key columns based on common patterns"""
        column_mapping = {
            'satker': [],
            'kode': [],
            'nama': [],
            'ikpa': [],
            'pagu': [],
            'realisasi': [],
            'persentase': [],
            'tahun': [],
            'bulan': []
        }
        
        # Define patterns for each category
        patterns = {
            'satker': [r'satker', r'satuan.*kerja', r'unit'],
            'kode': [r'kode', r'code', r'id'],
            'nama': [r'nama', r'name', r'uraian', r'description'],
            'ikpa': [r'ikpa', r'indikator', r'kinerja', r'nilai', r'skor'],
            'pagu': [r'pagu', r'anggaran', r'budget', r'alokasi'],
            'realisasi': [r'realisasi', r'belanja', r'pengeluaran'],
            'persentase': [r'persentase', r'persen', r'%', r'percentage'],
            'tahun': [r'tahun', r'year', r'thn'],
            'bulan': [r'bulan', r'month', r'bln']
        }
        
        for col in df.columns:
            col_lower = str(col).lower()
            
            for category, pattern_list in patterns.items():
                for pattern in pattern_list:
                    if re.search(pattern, col_lower):
                        column_mapping[category].append(col)
                        break
        
        return column_mapping
    
    def filter_valid_rows(self, df: pd.DataFrame, key_columns: List[str]) -> pd.DataFrame:
        """Filter out rows with missing data in key columns"""
        try:
            # Remove rows where all key columns are null
            if key_columns:
                valid_columns = [col for col in key_columns if col in df.columns]
                if valid_columns:
                    df_filtered = df.dropna(subset=valid_columns, how='all')
                    
                    # Remove empty rows (all columns null)
                    df_filtered = df_filtered.dropna(how='all')
                    
                    return df_filtered
            
            # If no key columns specified, just remove completely empty rows
            return df.dropna(how='all')
            
        except Exception as e:
            logger.error(f"Error filtering valid rows: {e}")
            return df
    
    def standardize_satker_names(self, df: pd.DataFrame, satker_columns: List[str]) -> pd.DataFrame:
        """Standardize satker names for consistency"""
        df_clean = df.copy()
        
        for col in satker_columns:
            if col in df_clean.columns:
                try:
                    # Clean text data
                    df_clean[col] = df_clean[col].astype(str)
                    
                    # Remove extra whitespace
                    df_clean[col] = df_clean[col].str.strip()
                    df_clean[col] = df_clean[col].str.replace(r'\s+', ' ', regex=True)
                    
                    # Standardize common abbreviations
                    replacements = {
                        r'\bKAB\b': 'KABUPATEN',
                        r'\bKOT\b': 'KOTA', 
                        r'\bKEC\b': 'KECAMATAN',
                        r'\bDINAS\b': 'DINAS',
                        r'\bBADAN\b': 'BADAN',
                        r'\bKANTOR\b': 'KANTOR'
                    }
                    
                    for pattern, replacement in replacements.items():
                        df_clean[col] = df_clean[col].str.replace(pattern, replacement, regex=True)
                    
                    # Convert to title case for consistency
                    df_clean[col] = df_clean[col].str.title()
                    
                except Exception as e:
                    logger.warning(f"Could not standardize satker names in column {col}: {e}")
        
        return df_clean
    
    def calculate_derived_metrics(self, df: pd.DataFrame, column_mapping: Dict[str, List[str]]) -> pd.DataFrame:
        """Calculate derived metrics like realization percentage"""
        df_derived = df.copy()
        
        try:
            # Calculate realization percentage if pagu and realisasi exist
            pagu_cols = column_mapping.get('pagu', [])
            realisasi_cols = column_mapping.get('realisasi', [])
            
            if pagu_cols and realisasi_cols:
                pagu_col = pagu_cols[0]
                realisasi_col = realisasi_cols[0]
                
                if pagu_col in df_derived.columns and realisasi_col in df_derived.columns:
                    # Ensure columns are numeric
                    df_derived[pagu_col] = pd.to_numeric(df_derived[pagu_col], errors='coerce')
                    df_derived[realisasi_col] = pd.to_numeric(df_derived[realisasi_col], errors='coerce')
                    
                    # Calculate percentage
                    df_derived['Persentase_Realisasi'] = (
                        df_derived[realisasi_col] / df_derived[pagu_col] * 100
                    ).round(2)
                    
                    # Calculate remaining budget
                    df_derived['Sisa_Anggaran'] = df_derived[pagu_col] - df_derived[realisasi_col]
            
        except Exception as e:
            logger.error(f"Error calculating derived metrics: {e}")
        
        return df_derived
    
    def process_dataframe(self, df: pd.DataFrame, processing_options: Dict[str, bool] = None) -> Dict[str, Any]:
        """Main processing function that applies all cleaning steps"""
        if processing_options is None:
            processing_options = {
                'clean_columns': True,
                'detect_numeric': True,
                'convert_numeric': True,
                'identify_keys': True,
                'filter_rows': True,
                'standardize_names': True,
                'calculate_derived': True
            }
        
        result = {
            'original_shape': df.shape,
            'processed_df': df.copy(),
            'processing_log': [],
            'column_mapping': {},
            'numeric_columns': [],
            'issues_found': []
        }
        
        try:
            # Step 1: Clean column names
            if processing_options.get('clean_columns', True):
                result['processed_df'] = self.clean_column_names(result['processed_df'])
                result['processing_log'].append("Column names cleaned")
            
            # Step 2: Detect numeric columns
            if processing_options.get('detect_numeric', True):
                result['numeric_columns'] = self.detect_numeric_columns(result['processed_df'])
                result['processing_log'].append(f"Detected {len(result['numeric_columns'])} numeric columns")
            
            # Step 3: Convert to numeric
            if processing_options.get('convert_numeric', True):
                result['processed_df'] = self.convert_to_numeric(
                    result['processed_df'], 
                    result['numeric_columns']
                )
                result['processing_log'].append("Converted columns to numeric format")
            
            # Step 4: Identify key columns
            if processing_options.get('identify_keys', True):
                result['column_mapping'] = self.identify_key_columns(result['processed_df'])
                result['processing_log'].append("Identified key column types")
            
            # Step 5: Filter valid rows
            if processing_options.get('filter_rows', True):
                key_cols = []
                for cols in result['column_mapping'].values():
                    key_cols.extend(cols)
                
                original_rows = len(result['processed_df'])
                result['processed_df'] = self.filter_valid_rows(result['processed_df'], key_cols[:3])
                new_rows = len(result['processed_df'])
                
                if original_rows != new_rows:
                    result['processing_log'].append(f"Filtered {original_rows - new_rows} invalid rows")
            
            # Step 6: Standardize names
            if processing_options.get('standardize_names', True):
                satker_cols = result['column_mapping'].get('satker', [])
                if satker_cols:
                    result['processed_df'] = self.standardize_satker_names(result['processed_df'], satker_cols)
                    result['processing_log'].append("Standardized satker names")
            
            # Step 7: Calculate derived metrics
            if processing_options.get('calculate_derived', True):
                result['processed_df'] = self.calculate_derived_metrics(result['processed_df'], result['column_mapping'])
                result['processing_log'].append("Calculated derived metrics")
            
            result['final_shape'] = result['processed_df'].shape
            result['processing_log'].append(f"Processing complete: {result['original_shape']} -> {result['final_shape']}")
            
        except Exception as e:
            logger.error(f"Error in data processing: {e}")
            result['issues_found'].append(f"Processing error: {str(e)}")
        
        return result


# Test function
def test_data_processor():
    """Test data processing functionality"""
    processor = DataProcessor()
    
    # Create sample data
    sample_data = {
        'Kode Satker': ['636960', '636961', '636962'],
        'Nama Satker': ['BADAN PUSAT STATISTIK KAB. TOBA SAMOSIR', 'DINAS PENDIDIKAN', 'KANTOR KESEHATAN'],
        'Nilai IKPA': ['74.4', '65.2', '58.9'],
        'Pagu Anggaran': ['1,000,000,000', '500,000,000', '750,000,000'],
        'Realisasi': ['740,000,000', '325,000,000', '590,000,000']
    }
    
    df = pd.DataFrame(sample_data)
    print("Original DataFrame:")
    print(df)
    print("\nData types:")
    print(df.dtypes)
    
    # Process the data
    result = processor.process_dataframe(df)
    
    print("\nProcessed DataFrame:")
    print(result['processed_df'])
    print("\nProcessed data types:")
    print(result['processed_df'].dtypes)
    print("\nProcessing log:")
    for log in result['processing_log']:
        print(f"- {log}")
    print(f"\nColumn mapping: {result['column_mapping']}")
    print(f"Numeric columns: {result['numeric_columns']}")


if __name__ == "__main__":
    test_data_processor()
