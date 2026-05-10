from __future__ import annotations

from ocode import Agent


def extract_shell_output(result) -> str:
    """Pull the raw shell output from tool-result parts if available."""
    for event in result.metadata.tool_events:
        # Tool-result parts contain output under different keys depending on version
        state = event.get("state", {})
        output = state.get("output") or state.get("metadata", {}).get("output")
        if output:
            return output
        # Fallback: look directly in the part data
        if event.get("type") == "tool-result":
            result_data = event.get("result") or event.get("output", "")
            if result_data:
                return str(result_data)
    return result.output


def main() -> None:
    agent = Agent(name="TerminalAgent")
    # run_shell sends the command to POST /session/:id/shell on the OpenCode server.
    # The command runs inside the OpenCode server process — NOT on the Python client machine.
    # The server's session working directory is used automatically.
    try:
        result = agent.run_shell("pwd && ls -la", return_result=True)
        print("\n--- Shell Output (runs on OpenCode server) ---")
        print(extract_shell_output(result))
    finally:
        agent.close()


if __name__ == "__main__":
    main()
