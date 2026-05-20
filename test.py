import google.generativeai as genai

genai.configure(api_key="AIzaSyA-Hw5Wyo6oeoPhysrriEf31wcvfawV0C4")

model = genai.GenerativeModel("gemini-1.5-flash")

response = model.generate_content("Say hello in one sentence")

print(response.text)