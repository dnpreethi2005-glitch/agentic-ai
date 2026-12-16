from httpx import ConnectError, TimeoutException
from ollama import ResponseError, chat

MODEL = "llama3.2:latest"


def main():
    print(f"Chatting with {MODEL}. Type 'exit' or 'quit' to stop.")
    conversation = []

    while True:
        try:
            user_message = input("You: ").strip()
        except EOFError:
            print("\nInput closed. Goodbye!")
            break

        if user_message.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        if not user_message:
            print("Please enter a message.")
            continue

        conversation.append({"role": "user", "content": user_message})

        try:
            response = chat(model=MODEL, messages=conversation)
        except (ConnectionError, ConnectError):
            conversation.pop()
            print("Could not connect to Ollama. Make sure Ollama is running.")
            continue
        except TimeoutException:
            conversation.pop()
            print("Ollama took too long to respond. Please try again.")
            continue
        except ResponseError as error:
            conversation.pop()
            print(f"Ollama error: {error.error}")
            continue

        assistant_message = response.message.content
        conversation.append({"role": "assistant", "content": assistant_message})
        print(f"AI: {assistant_message}\n")


if __name__ == "__main__":
    main()
