from __future__ import annotations

from ocode import Agent


def main() -> None:
    agent = Agent(
        name="MainAgent",
        system_prompt="You are a highly capable AI assistant that works through the OpenCode server.",
    )
    try:
        reply = agent.run(
            user_prompt="LIST ALL THE TOOLS, YOU CAN ACCESS",
        )
        print("\n--- Output ---")
        print(reply)
    finally:
        agent.close()


if __name__ == "__main__":
    main()
