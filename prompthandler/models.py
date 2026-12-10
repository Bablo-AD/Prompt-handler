from openai import OpenAI


class openai_chat_gpt:
    """
    Thin wrapper around the OpenAI chat completions API.

    Attributes:
        api_key (str): The OpenAI API key (falls back to the OPENAI_API_KEY
            environment variable when None).
        model (str): The name of the OpenAI model to use.
        MAX_TOKEN (int): The maximum number of tokens a conversation may use.
        temperature (float): Controls the randomness of the output.
    """

    def __init__(self, api_key=None, MAX_TOKEN=4096, temperature=0, model="gpt-4o-mini"):
        self.api_key = api_key
        self.model = model
        self.MAX_TOKEN = MAX_TOKEN
        self.temperature = temperature
        # OpenAI() reads OPENAI_API_KEY from the environment when api_key is None.
        self.client = OpenAI(api_key=api_key)

    def get_completion_for_message(self, message, temperature=None):
        """
        Generate a completion for a list of messages.

        Returns:
            tuple[str, int]: the assistant's reply and the prompt token count.
        """
        if temperature is None:
            temperature = self.temperature
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=message,
            temperature=temperature,
        )
        return completion.choices[0].message.content, completion.usage.prompt_tokens
