# Quick manual smoke test (needs OPENAI_API_KEY). For the automated tests
# that don't call the API, run: pytest
from dotenv import load_dotenv

from prompthandler import PromptHandler

load_dotenv()

model = PromptHandler()
model.add_system("You are a helpful assistant.", to_head=True)
model.chat()  # type \break to quit
