from openai import OpenAI
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API key
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

print("=" * 60)
print("Testing OpenAI API Key")
print("=" * 60)
print(f"\nAPI Key starts with: {OPENAI_API_KEY[:20]}..." if OPENAI_API_KEY else "NO API KEY FOUND!")
print(f"API Key length: {len(OPENAI_API_KEY)}" if OPENAI_API_KEY else "")
print()

if not OPENAI_API_KEY:
    print("❌ ERROR: OPENAI_API_KEY not found in .env file")
    exit(1)

try:
    client = OpenAI(api_key=OPENAI_API_KEY)
    
    print("Sending test request to OpenAI...")
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "user", "content": "Say 'Hello! API is working!' in exactly those words."}
        ],
        max_tokens=20
    )
    
    print("\n✅ SUCCESS! OpenAI API is working!")
    print(f"\nResponse: {response.choices[0].message.content}")
    print(f"\nModel used: {response.model}")
    print(f"Tokens used: {response.usage.total_tokens}")
    print("\n" + "=" * 60)
    print("Your OpenAI API key is valid and working! 🎉")
    print("=" * 60)
    
except Exception as e:
    print("\n❌ ERROR: OpenAI API call failed!")
    print(f"\nError type: {type(e).__name__}")
    print(f"Error message: {str(e)}")
    print("\n" + "=" * 60)
    print("Possible issues:")
    print("1. API key is invalid or expired")
    print("2. API key doesn't have proper permissions")
    print("3. No credits/billing set up on your OpenAI account")
    print("4. Rate limit exceeded")
    print("\nTo fix:")
    print("- Go to https://platform.openai.com/api-keys")
    print("- Create a new API key")
    print("- Update your .env file with the new key")
    print("=" * 60)