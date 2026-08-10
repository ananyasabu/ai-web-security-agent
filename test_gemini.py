# test_gemini.py
import google.generativeai as genai

# Replace with your actual key
API_KEY = "AIzaSyD3enb202D-anEa4DKPE26BHUOJuZrHBvQ"  # Using the key from your config

print(f"Testing API key: {API_KEY[:10]}...")

try:
    genai.configure(api_key=API_KEY)
    
    # List available models
    print("\n📋 Available models:")
    models = genai.list_models()
    found_models = False
    
    for model in models:
        if "generateContent" in model.supported_generation_methods:
            print(f"  ✅ {model.name}")
            found_models = True
    
    if not found_models:
        print("  No models with generateContent found")
    
    # Test generation with different model names
    print("\n🔄 Testing generation...")
    
    model_names_to_try = [
        "gemini-1.5-flash",
        "models/gemini-1.5-flash",
        "gemini-pro",
        "models/gemini-pro"
    ]
    
    for model_name in model_names_to_try:
        try:
            print(f"\nTrying model: {model_name}")
            model = genai.GenerativeModel(model_name)
            response = model.generate_content("Say hello in one word")
            print(f"✅ Success! Response: {response.text}")
            break
        except Exception as e:
            print(f"❌ Failed: {type(e).__name__}: {str(e)}")
    
except Exception as e:
    print(f"❌ Configuration error: {type(e).__name__}: {str(e)}")
