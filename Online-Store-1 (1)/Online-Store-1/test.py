from openai import OpenAI

client = OpenAI(
  api_key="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"
)

response = client.responses.create(
  model="gpt-4o-mini",
  input="write a haiku about ai",
  store=True,
)

print(response.output_text)