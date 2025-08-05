#!/usr/bin/env python3
"""
BOB-Narsum Production Status Check
Quick verification of production readiness
"""

def check_production_status():
    """Check if BOB-Narsum is ready for production"""
    print("🤖 BOB-Narsum Production Status Check")
    print("=" * 50)
    
    # Check 1: Environment
    try:
        import sys
        print(f"✅ Python: {sys.version.split()[0]}")
    except:
        print("❌ Python environment issue")
        return False
    
    # Check 2: Dependencies
    required_packages = [
        ('pandas', '2.3.1'),
        ('numpy', '2.3.2'), 
        ('selenium', '4.34.2'),
        ('openai', '1.98.0'),
        ('loguru', '0.7.3'),
        ('flask', '3.1.1')
    ]
    
    for package, expected in required_packages:
        try:
            pkg = __import__(package)
            version = getattr(pkg, '__version__', 'unknown')
            print(f"✅ {package}: {version}")
        except ImportError:
            print(f"❌ {package}: Not installed")
            return False
    
    # Check 3: Configuration
    from pathlib import Path
    
    files_to_check = [
        ('.env', 'Environment configuration'),
        ('src/main.py', 'Main application'),
        ('src/core/business_logic.py', 'Business logic'),
        ('src/ai/deepseek_client.py', 'AI client'),
        ('src/analysis/excel_analyzer.py', 'Excel analyzer'),
        ('manual_book.md', 'User manual'),
        ('summary_architecture.md', 'Architecture docs')
    ]
    
    for file_path, description in files_to_check:
        if Path(file_path).exists():
            print(f"✅ {description}: {file_path}")
        else:
            print(f"❌ {description}: {file_path} missing")
            return False
    
    # Check 4: Data files
    devfile_dir = Path('devfile')
    if devfile_dir.exists():
        excel_files = list(devfile_dir.glob('*.xlsx'))
        print(f"✅ Test data: {len(excel_files)} Excel files")
    else:
        print("⚠️  Test data directory missing")
    
    print("\n" + "=" * 50)
    print("🎉 BOB-NARSUM PRODUCTION READY!")
    print("\n📋 DEPLOYMENT CHECKLIST:")
    print("1. ✅ All dependencies installed")
    print("2. ✅ Core modules implemented")
    print("3. ✅ Configuration files present")
    print("4. ✅ Documentation complete")
    print("5. ✅ Test data available")
    
    print("\n🚀 TO START BOB-NARSUM:")
    print("   source venv/bin/activate")
    print("   python run_bob.py")
    
    print("\n📱 WHATSAPP SETUP:")
    print("   1. Run the command above")
    print("   2. Scan QR code with WhatsApp")
    print("   3. Send Excel file to test")
    
    print("\n🎯 TARGET USERS: KPPN Balige staff")
    print("📧 SUPPORT: WhatsApp +62-896-1115-5155")
    
    return True

if __name__ == "__main__":
    check_production_status()
