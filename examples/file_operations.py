from __future__ import annotations

from ocode import Agent


def main() -> None:
    # Tools must match valid OpenCode tool IDs (from GET /experimental/tool/ids).
    # "write" does not exist — use "create" for new files, "edit" for modifications.
    agent = Agent(name="FileAgent", agent="build", tools=["glob", "read", "create", "edit"])
    try:
        reply = agent.run(
            "Create a file called jokes.txt inside the project directory and write 3 jokes in it. "
            "Then read the file back and show me its contents. "
            "All operations should happen on the OpenCode server, in the project path provided.",
        )
        print("\n--- Output ---")
        print(reply)
    finally:
        agent.close()


if __name__ == "__main__":
    main()
