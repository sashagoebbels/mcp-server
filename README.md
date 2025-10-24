# User Inventory MCP Server

A Model Context Protocol (MCP) server for managing users with their usernames, email addresses, and hardware inventory.

## Features

- Create, read, update, and delete users in local database
- Store username, email address, and hardware inventory for each user
- Search users by username or email in local database
- Query hardware inventory for specific users
- **Persistent SQLite storage** (data persists across server restarts)
- **JumpCloud API integration** to search and query users from JumpCloud

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Run the server:

```bash
python server.py
```

Add sample users:

```bash
python add_users.py
```

## Database

The server uses SQLite for persistent storage. The database file `users_inventory.db` is created automatically in the same directory as the server.

## JumpCloud Integration

To enable JumpCloud integration, set the `JUMPCLOUD_API_KEY` environment variable:

```bash
export JUMPCLOUD_API_KEY="your_jumpcloud_api_key_here"
python server.py
```

To get a JumpCloud API key:
1. Log in to your JumpCloud admin console
2. Go to Settings → API Settings
3. Generate a new API key

Without the API key set, JumpCloud tools will return an error message with instructions.

## Available Tools

### Local Database Tools
1. **create_user** - Create a new user with username, email, and hardware inventory
2. **get_user** - Get user information by user ID
3. **list_users** - List all users in the local database
4. **search_users** - Search users by username or email in local database
5. **update_user** - Update user information
6. **delete_user** - Delete a user by ID
7. **get_hardware_inventory** - Get hardware inventory for a specific user

### JumpCloud Integration Tools
8. **search_jumpcloud_users** - Search users in JumpCloud by name, email, or username
9. **get_jumpcloud_user** - Get detailed information about a specific JumpCloud user by ID

## Example Usage in GitHub Copilot CLI

1. Add the MEC server to Copilot after starting copilot:
   ```
   /mcp add
   ```
2. Answer all the questions. The server type is local, the server command is `python server.py`.
3. Start typing the commands:
   ```
   add a user to the Inventory_Server
   ```

### Create a User
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "hardware_inventory": "MacBook Pro 16\", iPhone 14, iPad Air"
}
```

### Search Users
```json
{
  "query": "john"
}
```

### Update Hardware Inventory
```json
{
  "user_id": 1,
  "hardware_inventory": "MacBook Pro 16\", iPhone 15, iPad Air, Apple Watch"
}
```

## Running the tests

There is a test implementation in `pytest` and you can call it with:
```bash
pytest -s
```

## Configuration for Claude Desktop

Add this to your Claude Desktop configuration file:

**MacOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows**: `%APPDATA%/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "user-inventory": {
      "command": "python",
      "args": ["/path/to/mcp-server/server.py"]
    }
  }
}
```

## License

MIT
