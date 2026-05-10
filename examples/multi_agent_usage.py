from __future__ import annotations

from ocode import Agent


def main() -> None:
    planner = Agent(name="PlannerAgent", agent="plan")
    explorer = Agent(name="ExplorerAgent", agent="explore")
    try:
        planner_result = planner.run(
            "In 3 bullets, describe how this project is structured.",
            return_result=True,
        )

        explorer_result = explorer.run(
            "In 3 bullets, identify the most important files in this project and why they matter.",
            return_result=True,
        )

        print("\n--- Plan Agent ---")
        print(planner_result.output)
        print("\n--- Explore Agent ---")
        print(explorer_result.output)
    finally:
        planner.close()
        explorer.close()


if __name__ == "__main__":
    main()
