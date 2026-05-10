# ocode

Python orchestration layer for the [OpenCode Agent API](http://127.0.0.1:4096).

## Overview

`ocode` provides an ergonomic Python client for interacting with the OpenCode API. It handles creating sessions, managing state, orchestrating standard tool execution (like file ops, terminal, and MCP capabilities), and streams completions smoothly.

## Directory Structure
- `src/ocode/` - Core library
- `examples/` - Collection of usage examples
- `docs/` - Detailed documentation

## Setup

Create your environment file:
```bash
cp .env.example .env
```
And adjust `OPENCODE_PROJECT_PATH` to point to your current project.

## Installation

Install `ocode` directly from PyPI:

```bash
pip install ocode
```

### Local Development Setup

If you wish to run the examples or develop locally:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

## Using `ocode` as an Agent

The core of `ocode` is the `Agent` class, which delegates file operations, terminal commands, and tool executions to the OpenCode server without executing them directly on the Python client.

### Simple Task Execution

Instantiate an `Agent` and call its `.run()` method to execute tasks:

```python
from ocode import Agent

agent = Agent(
    name="MainAgent", 
    system_prompt="You are a helpful Python Assistant."
)
try:
    reply = agent.run("List all tools you have access to.")
    print(reply)
finally:
    agent.close()
```

### Multi-Agent Interaction

You can create specialized agents for different roles by specifying the `agent` parameter (e.g., `plan`, `explore`, or `build`):

```python
from ocode import Agent

planner = Agent(name="PlannerAgent", agent="plan")
explorer = Agent(name="ExplorerAgent", agent="explore")

# You can request the full Result object to get execution metadata:
plan_result = planner.run("Outline the project structure", return_result=True)
explore_result = explorer.run("Find important files", return_result=True)

print(plan_result.output)
planner.close()
explorer.close()
```

### Constraining Tools

To limit the agent's capabilities to only exactly what it needs, isolate its tool access:

```python
from ocode import Agent

# This agent can ONLY use the 'glob' and 'read' tools
agent = Agent(name="ReadAgent", agent="explore", tools=["glob", "read"])
reply = agent.run("Read the main configuration file.")
agent.close()
```

### Server-Side Shell Execution

You can bypass the standard LLM interpretation loop and run commands securely on the server's session shell by using `run_shell`:

```python
from ocode import Agent

agent = Agent(name="DevOpsAgent")
result = agent.run_shell("npm install && npm run build")
print(result)
agent.close()
```

### Streaming Asynchronous Events

If you want to stream SSE events as the OpenCode server processes asynchronous tasks, use `run_async()` combined with the `stream()` method:

```python
import threading, time
from ocode import Agent

agent = Agent(name="StreamingAgent")

def submit_prompt():
    time.sleep(0.5)
    agent.run_async("Describe this project and stream progress")

worker = threading.Thread(target=submit_prompt, daemon=True)
worker.start()

# Collect stream events (blocking)
events = agent.stream(limit=10)
for event in events:
    print(event.type)

agent.close()
```

### Additional SDK Services

The OpenCode agent layer also gives you rich abstractions for discovering API limits, searching for files dynamically, and setting global configs dynamically:
```python
agent = Agent()

# Discover tools matching provider configurations
tools = agent.list_tools(provider="anthropic", model="claude-3-5-sonnet")

# Real-time server symbol parsing
symbols = agent.find_symbols("class OpenCodeClient")
```

For the complete REST API specification, see [docs/api.md](docs/api.md).
