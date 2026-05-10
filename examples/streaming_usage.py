from __future__ import annotations

import threading
import time

from ocode import Agent


def main() -> None:
    agent = Agent(name="StreamingAgent")

    try:
        def submit_prompt() -> None:
            time.sleep(0.5)
            agent.run_async(
                "Describe the current project and stream progress while working.",
            )

        worker = threading.Thread(target=submit_prompt, daemon=True)
        worker.start()
        events = agent.stream(limit=10)
        print("\n--- Stream Events ---")
        for event in events:
            print(event.type)
    finally:
        agent.close()


if __name__ == "__main__":
    main()
