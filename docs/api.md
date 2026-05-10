# OpenCode Agent API Documentation

Complete API reference for building agents with OpenCode.

## Base URL

```
http://localhost:4096
```

---

## Table of Contents

1. [Providers &amp; Models](#providers--models)
2. [Sessions](#sessions)
3. [Messages](#messages)
4. [Tools](#tools)
5. [Files](#files)
6. [Terminal](#terminal)
7. [MCP](#mcp)
8. [Commands](#commands)
9. [Agents](#agents)
10. [Events](#events)

---

## Providers & Models

List available AI providers and their models.

### List Providers with Default Models

**Endpoint:** `GET /config/providers`

```bash
curl http://localhost:4096/config/providers
```

**Response:**

```json
{
  "providers": [
    {
      "id": "anthropic",
      "name": "Anthropic",
      "models": ["claude-3-5-sonnet-20241022", "claude-3-opus-20240229"]
    }
  ],
  "default": {
    "small": "anthropic/claude-3-haiku-20240307",
    "claude-sonnet": "anthropic/claude-3-5-sonnet-20241022"
  }
}
```

---

## Sessions

Manage OpenCode sessions - the core unit of work.

### List All Sessions

**Endpoint:** `GET /session`

```bash
curl http://localhost:4096/session
```

**Response:**

```json
[
  {
    "id": "ses_abc123",
    "slug": "my-project",
    "title": "Working on API integration",
    "directory": "/path/to/project",
    "version": "1.0.0",
    "time": {
      "created": 1700000000,
      "updated": 1700000100
    }
  }
]
```

### Create Session

**Endpoint:** `POST /session`

```bash
curl -X POST http://localhost:4096/session \
  -H "Content-Type: application/json" \
  -d '{
    "title": "New Agent Task"
  }'
```

**Request Body:**

| Field    | Type   | Description                             |
| -------- | ------ | --------------------------------------- |
| parentID | string | Optional parent session ID to fork from |
| title    | string | Optional session title                  |

**Response:**

```json
{
  "id": "ses_new123",
  "title": "New Agent Task",
  "directory": "/path/to/project",
  ...
}
```

### Get Session Status

**Endpoint:** `GET /session/status`

```bash
curl http://localhost:4096/session/status
```

**Response:**

```json
{
  "ses_abc123": {
    "status": "idle",
    "activeForm": null
  },
  "ses_working": {
    "status": "running",
    "activeForm": "Thinking..."
  }
}
```

### Get Session Details

**Endpoint:** `GET /session/:id`

```bash
curl http://localhost:4096/session/ses_abc123
```

### Update Session

**Endpoint:** `PATCH /session/:id`

```bash
curl -X PATCH http://localhost:4096/session/ses_abc123 \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title"}'
```

### Delete Session

**Endpoint:** `DELETE /session/:id`

```bash
curl -X DELETE http://localhost:4096/session/ses_abc123
```

### Abort Running Session

**Endpoint:** `POST /session/:id/abort`

```bash
curl -X POST http://localhost:4096/session/ses_abc123/abort
```

### Fork Session

**Endpoint:** `POST /session/:id/fork`

```bash
curl -X POST http://localhost:4096/session/ses_abc123/fork \
  -H "Content-Type: application/json" \
  -d '{"messageID": "msg_xyz"}'
```

### Share Session

**Endpoint:** `POST /session/:id/share`

```bash
curl -X POST http://localhost:4096/session/ses_abc123/share
```

**Response:**

```json
{
  "id": "ses_abc123",
  "share": {
    "url": "https://opencode.ai/share/abc123"
  }
}
```

### Unshare Session

**Endpoint:** `DELETE /session/:id/share`

```bash
curl -X DELETE http://localhost:4096/session/ses_abc123/share
```

### Get Session Diff

**Endpoint:** `GET /session/:id/diff`

```bash
curl "http://localhost:4096/session/ses_abc123/diff?messageID=msg_xyz"
```

### Revert Message

**Endpoint:** `POST /session/:id/revert`

```bash
curl -X POST http://localhost:4096/session/ses_abc123/revert \
  -H "Content-Type: application/json" \
  -d '{"messageID": "msg_xyz", "partID": "prt_123"}'
```

### Get Session Children

**Endpoint:** `GET /session/:id/children`

```bash
curl http://localhost:4096/session/ses_abc123/children
```

### Get Session Todos

**Endpoint:** `GET /session/:id/todo`

```bash
curl http://localhost:4096/session/ses_abc123/todo
```

**Response:**

```json
[
  {
    "id": "todo_1",
    "content": "Implement authentication",
    "status": "pending"
  },
  {
    "id": "todo_2", 
    "content": "Write tests",
    "status": "completed"
  }
]
```

---

## Messages

Send messages to agents and receive responses.

### List Messages

**Endpoint:** `GET /session/:id/message`

```bash
curl "http://localhost:4096/session/ses_abc123/message?limit=10"
```

**Response:**

```json
[
  {
    "info": {
      "id": "msg_001",
      "role": "user",
      "time": 1700000000
    },
    "parts": [
      {
        "type": "text",
        "text": "Hello, help me build a web app"
      }
    ]
  },
  {
    "info": {
      "id": "msg_002", 
      "role": "assistant",
      "time": 1700000001
    },
    "parts": [
      {
        "type": "text",
        "text": "I'll help you build a web app."
      },
      {
        "type": "tool-call",
        "tool": "tool_use",
        "id": "tool_1",
        "input": {"command": "ls -la"}
      }
    ]
  }
]
```

### Send Message (Blocking)

**Endpoint:** `POST /session/:id/message`

Send a message and wait for the agent's response.

```bash
curl -X POST http://localhost:4096/session/ses_abc123/message \
  -H "Content-Type: application/json" \
  -d '{
    "parts": [
      { "type": "text", "text": "Create a hello world file" }
    ]
  }'
```

**Request Body:**

| Field     | Type     | Description                                               |
| --------- | -------- | --------------------------------------------------------- |
| messageID | string   | Optional reply to specific message                        |
| model     | string   | Optional model override (e.g., "anthropic/claude-3-opus") |
| agent     | string   | Optional agent to use (e.g., "build", "plan")             |
| noReply   | boolean  | Don't wait for response                                   |
| system    | string   | Optional system prompt                                    |
| tools     | string[] | Optional tool whitelist                                   |
| parts     | object[] | Message content parts                                     |

**Part Types:**

- `{ "type": "text", "text": "..." }` - Text content
- `{ "type": "image", "path": "..." }` - Image input
- `{ "type": "attach", "path": "..." }` - File attachment

**Response:**

```json
{
  "info": {
    "id": "msg_response",
    "role": "assistant",
    "time": 1700000100
  },
  "parts": [
    {
      "type": "text",
      "text": "I'll create a hello world file for you."
    },
    {
      "type": "tool-call",
      "tool": "Bash",
      "input": {
        "command": "echo 'Hello World' > hello.txt"
      }
    },
    {
      "type": "tool-result",
      "tool": "Bash",
      "result": "File created successfully"
    },
    {
      "type": "text",
      "text": "Done! I've created hello.txt with 'Hello World'."
    }
  ]
}
```

### Send Message (Async)

**Endpoint:** `POST /session/:id/prompt_async`

Send message without waiting for response. Returns `204 No Content`.

```bash
curl -X POST http://localhost:4096/session/ses_abc123/prompt_async \
  -H "Content-Type: application/json" \
  -d '{
    "parts": [{ "type": "text", "text": "Build a large project" }]
  }'
```

### Get Message Details

**Endpoint:** `GET /session/:id/message/:messageID`

```bash
curl http://localhost:4096/session/ses_abc123/message/msg_001
```

### Execute Slash Command

**Endpoint:** `POST /session/:id/command`

```bash
curl -X POST http://localhost:4096/session/ses_abc123/command \
  -H "Content-Type: application/json" \
  -d '{
    "command": "commit",
    "arguments": { "message": "Add new feature" }
  }'
```

---

## Tools

Tools are capabilities the agent can use (file operations, shell commands, etc.).

### List Tool IDs

**Endpoint:** `GET /experimental/tool/ids`

```bash
curl http://localhost:4096/experimental/tool/ids
```

**Response:**

```json
{
  "ids": [
    "Bash",
    "grep",
    "glob",
    "read",
    "edit",
    "insert",
    "create",
    "str_replace_editor",
    "web-fetch",
    "mcp"
  ]
}
```

### List Tools with Schemas

**Endpoint:** `GET /experimental/tool`

```bash
curl "http://localhost:4096/experimental/tool?provider=anthropic&model=claude-3-5-sonnet"
```

**Response:**

```json
{
  "tools": [
    {
      "name": "Bash",
      "description": "Execute shell commands",
      "inputSchema": {
        "type": "object",
        "properties": {
          "command": {
            "type": "string",
            "description": "The shell command to execute"
          }
        },
        "required": ["command"]
      }
    },
    {
      "name": "Read",
      "description": "Read file contents",
      "inputSchema": {
        "type": "object",
        "properties": {
          "path": { "type": "string" },
          "offset": { "type": "number" },
          "limit": { "type": "number" }
        },
        "required": ["path"]
      }
    }
  ]
}
```

---

## Files

File system operations for agents.

### List Files

**Endpoint:** `GET /file`

```bash
curl "http://localhost:4096/file?path=/path/to/project"
```

**Response:**

```json
[
  {
    "path": "src",
    "type": "directory",
    "children": ["index.js", "app.js"]
  },
  {
    "path": "package.json",
    "type": "file"
  }
]
```

### Get File Content

**Endpoint:** `GET /file/content`

```bash
curl "http://localhost:4096/file/content?path=/path/to/project/src/index.js"
```

**Response:**

```json
{
  "content": "console.log('Hello World');",
  "encoding": "utf-8"
}
```

### Get File Status

**Endpoint:** `GET /file/status`

```bash
curl http://localhost:4096/file/status
```

**Response:**

```json
[
  {
    "path": "src/index.js",
    "status": "modified",
    "staged": false
  }
]
```

### Search Files

**Endpoint:** `GET /find/file`

```bash
curl "http://localhost:4096/find/file?query=component&type=file&limit=10"
```

**Query Parameters:**

| Parameter | Type   | Description                   |
| --------- | ------ | ----------------------------- |
| query     | string | Search string (fuzzy match)   |
| type      | string | Filter: "file" or "directory" |
| directory | string | Override project root         |
| limit     | number | Max results (1-200)           |

**Response:**

```json
[
  "src/components/Button.jsx",
  "src/components/Card.jsx",
  "src/components/Modal.jsx"
]
```

### Search Symbols

**Endpoint:** `GET /find/symbol`

```bash
curl "http://localhost:4096/find/symbol?query=useState"
```

**Response:**

```json
[
  {
    "name": "useState",
    "path": "src/App.jsx",
    "line": 5,
    "kind": "function"
  }
]
```

### Search in Files

**Endpoint:** `GET /find`

```bash
curl "http://localhost:4096/find?pattern=function+hello"
```

**Response:**

```json
[
  {
    "path": "src/index.js",
    "lines": "function hello() {",
    "line_number": 10,
    "absolute_offset": 150,
    "submatches": [
      { "match": "function", "start": 0, "end": 8 },
      { "match": "hello", "start": 9, "end": 14 }
    ]
  }
]
```

---

## Terminal

Execute shell commands through the agent.

### Run Shell Command

**Endpoint:** `POST /session/:id/shell`

```bash
curl -X POST http://localhost:4096/session/ses_abc123/shell \
  -H "Content-Type: application/json" \
  -d '{
    "agent": "build",
    "command": "npm install"
  }'
```

**Request Body:**

| Field   | Type   | Description              |
| ------- | ------ | ------------------------ |
| agent   | string | Agent to use             |
| model   | string | Optional model override  |
| command | string | Shell command to execute |

**Response:**

```json
{
  "info": {
    "id": "msg_shell",
    "role": "assistant"
  },
  "parts": [
    {
      "type": "tool-call",
      "tool": "Bash",
      "input": { "command": "npm install" }
    },
    {
      "type": "tool-result",
      "tool": "Bash",
      "result": "added 1234 packages in 45s"
    }
  ]
}
```

---

## MCP

Model Context Protocol server management.

### Get MCP Status

**Endpoint:** `GET /mcp`

```bash
curl http://localhost:4096/mcp
```

**Response:**

```json
{
  "filesystem": {
    "status": "running",
    "tools": ["read_file", "write_file", "list_directory"]
  }
}
```

### Add MCP Server Dynamically

**Endpoint:** `POST /mcp`

```bash
curl -X POST http://localhost:4096/mcp \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-mcp-server",
    "config": {
      "command": "npx",
      "args": ["-y", "@myorg/mcp-server"]
    }
  }'
```

---

## Commands

List available slash commands.

### List Commands

**Endpoint:** `GET /command`

```bash
curl http://localhost:4096/command
```

**Response:**

```json
[
  {
    "name": "commit",
    "description": "Create a git commit",
    "arguments": [
      { "name": "message", "required": true }
    ]
  },
  {
    "name": "branch",
    "description": "Manage git branches"
  }
]
```

---

## Agents

### List Agents

**Endpoint:** `GET /agent`

```bash
curl http://localhost:4096/agent
```

**Response:**

```json
[
  {
    "id": "build",
    "name": "Build",
    "description": "Primary agent for implementing code"
  },
  {
    "id": "plan",
    "name": "Plan",
    "description": "Planning and analysis agent"
  },
  {
    "id": "explore",
    "name": "Explore",
    "description": "Codebase exploration agent"
  }
]
```

---

## Events

Real-time event streaming.

### Subscribe to Events

**Endpoint:** `GET /event`

Server-Sent Events stream for real-time updates.

```javascript
const eventSource = new EventSource('http://localhost:4096/event');

eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(data.type, data.payload);
};
```

### Event Types

| Event                  | Description                     |
| ---------------------- | ------------------------------- |
| `server.connected`   | Server connection established   |
| `session.created`    | New session created             |
| `session.updated`    | Session updated                 |
| `session.deleted`    | Session deleted                 |
| `session.status`     | Session status changed          |
| `message.updated`    | New message in session          |
| `message.part.delta` | Streaming message part          |
| `workspace.ready`    | Workspace ready                 |
| `workspace.failed`   | Workspace initialization failed |
| `permission.asked`   | Permission requested            |
| `permission.replied` | Permission response             |

---

## Project

### Get Current Project

**Endpoint:** `GET /project/current`

```bash
curl http://localhost:4096/project/current
```

### Get Current Path

**Endpoint:** `GET /path`

```bash
curl http://localhost:4096/path
```

### Get VCS Info

**Endpoint:** `GET /vcs`

```bash
curl http://localhost:4096/vcs
```

---

## Quick Start Example

```javascript
const BASE = 'http://localhost:4096';

async function runAgent(task) {
  // 1. Create a session
  const session = await fetch(`${BASE}/session`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title: 'Agent Task' })
  }).then(r => r.json());

  const sessionId = session.id;

  // 2. Send a message
  const response = await fetch(`${BASE}/session/${sessionId}/message`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      parts: [{ type: 'text', text: task }]
    })
  }).then(r => r.json());

  // 3. Process response
  console.log('Response:', response.parts);

  // 4. Listen for events
  const events = new EventSource(`${BASE}/event`);
  events.onmessage = (e) => {
    console.log('Event:', JSON.parse(e.data));
  };
}

// Usage
runAgent('Create a hello world Python script');
```

---

## Error Handling

| Status | Description  |
| ------ | ------------ |
| 200    | Success      |
| 400    | Bad Request  |
| 404    | Not Found    |
| 500    | Server Error |

Error response:

```json
{
  "error": "Error message"
}
```
