import google.generativeai as genai

def check_gemini_api(api_key):
    genai.configure(api_key=api_key)
    try:
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content("Hello Gemini, are you working?")
        print("Gemini API response:", response.text)
        return True
    except Exception as e:
        print("Gemini API error:", e)
        return False

if __name__ == "__main__":
    # Replace with your actual API key
    api_key = "AIzaSyBIDQFBufjHzvJhMsXJzXdxnhSAUrXWGH4"
    check_gemini_api(api_key)
