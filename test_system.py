#!/usr/bin/env python3
"""
Test script untuk BOB-Narsum sistem
Menguji semua komponen utama tanpa memerlukan WhatsApp aktif
"""

import sys
import os
import asyncio
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test semua import module"""
    print("🔍 Testing imports...")
    
    try:
        sys.path.insert(0, 'src')
        from core.business_logic import BOBNarsumBot
        print("✅ BOBNarsumBot import success")
    except Exception as e:
        print(f"❌ BOBNarsumBot import failed: {e}")
        return False
    
    try:
        from ai.deepseek_client import DeepSeekClient
        print("✅ DeepSeekClient import success")
    except Exception as e:
        print(f"❌ DeepSeekClient import failed: {e}")
        return False
    
    try:
        from analysis.excel_analyzer import ExcelAnalyzer
        print("✅ ExcelAnalyzer import success")
    except Exception as e:
        print(f"❌ ExcelAnalyzer import failed: {e}")
        return False
        
    try:
        from core.ikpa_calculator import IKPACalculator
        print("✅ IKPACalculator import success")
    except Exception as e:
        print(f"❌ IKPACalculator import failed: {e}")
        return False
    
    return True

def test_excel_analysis():
    """Test Excel analysis dengan test data"""
    print("\n📊 Testing Excel Analysis...")
    
    try:
        from analysis.excel_analyzer import ExcelAnalyzer
        analyzer = ExcelAnalyzer()
        
        # Check if test file exists  
        test_file = Path("devfile/test_data.xlsx")
        if test_file.exists():
            print(f"✅ Test file found: {test_file}")
            
            # Test analysis
            result = analyzer.analyze_file(str(test_file))
            if isinstance(result, dict) and 'file_type' in result:
                print(f"✅ Analysis result: {result['file_type']}")
                print(f"✅ Summary: {result.get('summary', 'No summary')[:100]}...")
            else:
                print(f"⚠️  Analysis returned: {type(result)}")
            
        else:
            print("⚠️  Test file not found, creating dummy test...")
            # Create simple test
            import pandas as pd
            df = pd.DataFrame({
                'Bagian Anggaran': ['001', '002'],
                'Pagu': [1000000, 2000000],
                'Realisasi': [800000, 1500000]
            })
            
            test_result = analyzer._analyze_budget_data(df)
            print(f"✅ Dummy analysis success: {len(test_result)} items")
            
        return True
        
    except Exception as e:
        print(f"❌ Excel analysis failed: {e}")
        return False

def test_ikpa_calculation():
    """Test IKPA calculation"""
    print("\n🧮 Testing IKPA Calculation...")
    
    try:
        from core.ikpa_calculator import IKPACalculator
        calculator = IKPACalculator()
        
        # Test basic IKPA
        ikpa = calculator.calculate_basic_ikpa(800000, 1000000)
        print(f"✅ Basic IKPA: {ikpa:.2f}%")
        
        # Test performance category  
        category = calculator.get_performance_category(ikpa)
        print(f"✅ Performance Category: {category}")
        
        # Test weighted IKPA with proper format
        budget_data = [
            {"pagu": 1000000, "realisasi": 800000, "weight": 0.5},
            {"pagu": 2000000, "realisasi": 1600000, "weight": 0.5}
        ]
        
        weighted_ikpa = calculator.calculate_weighted_ikpa(budget_data)
        print(f"✅ Weighted IKPA: {weighted_ikpa:.2f}%")
        
        return True
        
    except Exception as e:
        print(f"❌ IKPA calculation failed: {e}")
        return False

def test_ai_client():
    """Test AI client configuration"""
    print("\n🤖 Testing AI Client...")
    
    try:
        from ai.deepseek_client import DeepSeekClient
        
        # Test initialization without actual API call
        client = DeepSeekClient()
        print("✅ DeepSeekClient initialized")
        
        # Test system prompt generation
        system_prompt = client._get_general_system_prompt()
        print(f"✅ System prompt generated: {len(system_prompt)} characters")
        
        return True
        
    except Exception as e:
        print(f"❌ AI client test failed: {e}")
        return False

async def test_business_logic():
    """Test business logic integration"""
    print("\n🏢 Testing Business Logic...")
    
    try:
        from core.business_logic import BOBNarsumBot
        
        # Initialize bot (without starting services)
        bot = BOBNarsumBot()
        print("✅ BOBNarsumBot initialized")
        
        # Test configuration loading
        config_loaded = hasattr(bot, 'config') and bot.config is not None
        print(f"✅ Configuration loaded: {config_loaded}")
        
        return True
        
    except Exception as e:
        print(f"❌ Business logic test failed: {e}")
        return False

async def main():
    """Main test function"""
    print("🚀 BOB-Narsum System Test\n" + "="*50)
    
    tests = [
        ("Import Test", test_imports),
        ("Excel Analysis Test", test_excel_analysis), 
        ("IKPA Calculation Test", test_ikpa_calculation),
        ("AI Client Test", test_ai_client),
        ("Business Logic Test", test_business_logic)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name}...")
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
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
        print("🎉 All tests PASSED! BOB-Narsum system ready!")
        return True
    else:
        print("⚠️  Some tests failed. Check errors above.")
        return False

if __name__ == "__main__":
    asyncio.run(main())
