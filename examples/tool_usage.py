from __future__ import annotations

from ocode import Agent


def main() -> None:
    agent = Agent(name="ToolAgent", agent="explore", tools=["glob", "read"])
    try:
        reply = agent.run(
            "Use the available tools to inspect the current workspace and summarize what files are present.",
        )
        print("\n--- Output ---")
        print(reply)
    finally:
        agent.close()


if __name__ == "__main__":
    main()
