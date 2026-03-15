from core.bootstrap import bootstrap
from core.controller import Controller
from core.action_registry import ActionRegistry
from llm.client import LLMClient
from config.settings import (
    OPENAI_API_KEY,
    LLM_MAX_TOKENS,
    LLM_MAX_TOOL_CALLS,
    LLM_TEMPERATURE,
    LLM_TIMEOUT,
    LLM_TOOL_CHOICE,
    DEFAULT_LLM_MODEL,
)


def build_client() -> LLMClient:
    registry = ActionRegistry()
    controller = Controller(registry)

    return LLMClient(
        controller=controller,
        api_key=OPENAI_API_KEY,
        model=DEFAULT_LLM_MODEL,
        timeout=LLM_TIMEOUT,
        tool_choice=LLM_TOOL_CHOICE,
        max_tokens=LLM_MAX_TOKENS,
        max_tool_calls=LLM_MAX_TOOL_CALLS,
        temperature=LLM_TEMPERATURE,
    )


def main():
    bootstrap()
    client = build_client()

    print("Assistente iniciado. Digite 0 para sair.\n")

    while True:
        try:
            user_message = input("Mensagem do usuário: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nEncerrando assistente.")
            break

        if user_message == "0":
            print("Encerrando assistente.")
            break

        if not user_message:
            continue

        try:
            response = client.generate_response(user_message)
            print(response.message)
        except Exception as e:
            print(f"Erro durante a execução: {e}")


if __name__ == "__main__":
    main()