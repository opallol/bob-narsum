#!/usr/bin/env python3
"""
Simple test script untuk BOB-Narsum sistem
Test individual components
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_basic_functionality():
    """Test basic functionality without complex imports"""
    print("🔍 Testing basic functionality...")
    
    # Test 1: Python environment
    print(f"✅ Python version: {sys.version}")
    
    # Test 2: Required packages
    try:
        import pandas as pd
        print(f"✅ Pandas: {pd.__version__}")
    except ImportError as e:
        print(f"❌ Pandas import failed: {e}")
        return False
    
    try:
        import numpy as np
        print(f"✅ NumPy: {np.__version__}")
    except ImportError as e:
        print(f"❌ NumPy import failed: {e}")
        return False
    
    try:
        import openai
        print(f"✅ OpenAI: {openai.__version__}")
    except ImportError as e:
        print(f"❌ OpenAI import failed: {e}")
        return False
    
    try:
        from selenium import webdriver
        print("✅ Selenium imported successfully")
    except ImportError as e:
        print(f"❌ Selenium import failed: {e}")
        return False
    
    try:
        from loguru import logger
        print("✅ Loguru imported successfully")
    except ImportError as e:
        print(f"❌ Loguru import failed: {e}")
        return False
    
    return True

def test_simple_calculations():
    """Test simple IKPA calculations"""
    print("\n🧮 Testing simple calculations...")
    
    try:
        # Simple IKPA calculation
        pagu = 1000000
        realisasi = 800000
        target = 95  # target percentage
        
        realization_percentage = (realisasi / pagu) * 100
        ikpa_score = (realization_percentage / target) * 100
        
        print(f"✅ Pagu: Rp {pagu:,}")
        print(f"✅ Realisasi: Rp {realisasi:,}")
        print(f"✅ Realization: {realization_percentage:.2f}%")
        print(f"✅ IKPA Score: {ikpa_score:.2f}%")
        
        # Performance category
        if ikpa_score >= 100:
            category = "Sangat Baik"
        elif ikpa_score >= 80:
            category = "Baik"
        elif ikpa_score >= 60:
            category = "Cukup"
        else:
            category = "Kurang"
        
        print(f"✅ Category: {category}")
        
        return True
        
    except Exception as e:
        print(f"❌ Calculation failed: {e}")
        return False

def test_file_operations():
    """Test basic file operations"""
    print("\n📁 Testing file operations...")
    
    try:
        # Test data folder exists
        data_folder = Path("devfile")
        if data_folder.exists():
            print(f"✅ Data folder found: {data_folder}")
            
            # List files
            files = list(data_folder.glob("*.xlsx"))
            print(f"✅ Found {len(files)} Excel files")
            
            for file in files[:3]:  # Show first 3 files
                print(f"   - {file.name}")
        else:
            print("⚠️  Data folder not found")
        
        # Test basic pandas operations
        import pandas as pd
        df = pd.DataFrame({
            'Bagian': ['001', '002', '003'],
            'Pagu': [1000000, 2000000, 1500000],
            'Realisasi': [800000, 1800000, 1400000]
        })
        
        print(f"✅ Created test DataFrame: {df.shape}")
        print(f"✅ Total Pagu: Rp {df['Pagu'].sum():,}")
        print(f"✅ Total Realisasi: Rp {df['Realisasi'].sum():,}")
        
        return True
        
    except Exception as e:
        print(f"❌ File operations failed: {e}")
        return False

def test_config_and_env():
    """Test configuration and environment"""
    print("\n⚙️  Testing configuration...")
    
    try:
        # Check for .env file
        env_file = Path(".env")
        if env_file.exists():
            print("✅ .env file found")
        else:
            print("⚠️  .env file not found (will be created for deployment)")
        
        # Test environment variables
        import os
        whatsapp_number = os.getenv("WHATSAPP_NUMBER", "Not set")
        deepseek_key = os.getenv("DEEPSEEK_API_KEY", "Not set")
        
        print(f"✅ WhatsApp Number: {whatsapp_number[:10]}..." if len(whatsapp_number) > 10 else f"✅ WhatsApp Number: {whatsapp_number}")
        print(f"✅ DeepSeek API Key: {'Set' if deepseek_key != 'Not set' else 'Not set'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 BOB-Narsum Simple System Test\n" + "="*50)
    
    tests = [
        ("Basic Functionality", test_basic_functionality),
        ("Simple Calculations", test_simple_calculations),
        ("File Operations", test_file_operations),
        ("Configuration", test_config_and_env)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name}...")
        try:
            result = test_func()
            if result:
                passed += 1
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} ERROR: {e}")
    
    print(f"\n" + "="*50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All basic tests PASSED! BOB-Narsum environment ready!")
        print("\n📌 Next steps:")
        print("   1. Configure .env file with API keys")
        print("   2. Test WhatsApp integration")
        print("   3. Run full system test")
    else:
        print("⚠️  Some tests failed. Please fix issues before proceeding.")
    
    return passed == total

if __name__ == "__main__":
    main()
