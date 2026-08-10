# test_import.py
try:
    from alerts.session_manager import session_manager
    print("✅ Successfully imported session_manager")
    print(f"session_manager type: {type(session_manager)}")
except ImportError as e:
    print(f"❌ Import failed: {e}")
