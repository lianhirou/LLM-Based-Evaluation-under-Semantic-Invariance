# from api_utils import call_chat_model
#
# response = call_chat_model(
#     model="gpt-4o-mini",
#     prompt="Say hello in one sentence.",
# )
#
# print(response)
#



from google import genai

client = genai.Client()

response = client.models.generate_content(
    model="gemini-3.1-pro-preview",
    contents="Explain how AI works in a few words",
)

print(response.text)