#!/usr/bin/env python3
"""
MCP Server for User and Hardware Inventory Management
"""

import asyncio
import json
from typing import Any
from mcp.server import Server
from mcp.types import Tool, TextContent, Resource, Prompt
import mcp.server.stdio

# In-memory database for users
users_db = {}
next_user_id = 1


app = Server("user-inventory-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="create_user",
            description="Create a new user with username, email, and hardware inventory",
            inputSchema={
                "type": "object",
                "properties": {
                    "username": {
                        "type": "string",
                        "description": "The username for the new user"
                    },
                    "email": {
                        "type": "string",
                        "description": "The email address for the user"
                    },
                    "hardware_inventory": {
                        "type": "string",
                        "description": "Hardware inventory information for the user"
                    }
                },
                "required": ["username", "email"]
            }
        ),
        Tool(
            name="get_user",
            description="Get user information by user ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "integer",
                        "description": "The ID of the user to retrieve"
                    }
                },
                "required": ["user_id"]
            }
        ),
        Tool(
            name="list_users",
            description="List all users in the system",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="search_users",
            description="Search users by username or email",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query to match against username or email"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="update_user",
            description="Update user information",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "integer",
                        "description": "The ID of the user to update"
                    },
                    "username": {
                        "type": "string",
                        "description": "Updated username (optional)"
                    },
                    "email": {
                        "type": "string",
                        "description": "Updated email address (optional)"
                    },
                    "hardware_inventory": {
                        "type": "string",
                        "description": "Updated hardware inventory (optional)"
                    }
                },
                "required": ["user_id"]
            }
        ),
        Tool(
            name="delete_user",
            description="Delete a user by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "integer",
                        "description": "The ID of the user to delete"
                    }
                },
                "required": ["user_id"]
            }
        ),
        Tool(
            name="get_hardware_inventory",
            description="Get hardware inventory for a specific user",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "integer",
                        "description": "The ID of the user"
                    }
                },
                "required": ["user_id"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    global next_user_id
    
    if name == "create_user":
        username = arguments.get("username")
        email = arguments.get("email")
        hardware_inventory = arguments.get("hardware_inventory", "")
        
        user_id = next_user_id
        next_user_id += 1
        
        users_db[user_id] = {
            "id": user_id,
            "username": username,
            "email": email,
            "hardware_inventory": hardware_inventory
        }
        
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "user_id": user_id,
                "user": users_db[user_id]
            }, indent=2)
        )]
    
    elif name == "get_user":
        user_id = arguments.get("user_id")
        
        if user_id not in users_db:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": False,
                    "error": f"User with ID {user_id} not found"
                }, indent=2)
            )]
        
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "user": users_db[user_id]
            }, indent=2)
        )]
    
    elif name == "list_users":
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "count": len(users_db),
                "users": list(users_db.values())
            }, indent=2)
        )]
    
    elif name == "search_users":
        query = arguments.get("query", "").lower()
        
        matching_users = [
            user for user in users_db.values()
            if query in user["username"].lower() or query in user["email"].lower()
        ]
        
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "count": len(matching_users),
                "users": matching_users
            }, indent=2)
        )]
    
    elif name == "update_user":
        user_id = arguments.get("user_id")
        
        if user_id not in users_db:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": False,
                    "error": f"User with ID {user_id} not found"
                }, indent=2)
            )]
        
        if "username" in arguments:
            users_db[user_id]["username"] = arguments["username"]
        if "email" in arguments:
            users_db[user_id]["email"] = arguments["email"]
        if "hardware_inventory" in arguments:
            users_db[user_id]["hardware_inventory"] = arguments["hardware_inventory"]
        
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "user": users_db[user_id]
            }, indent=2)
        )]
    
    elif name == "delete_user":
        user_id = arguments.get("user_id")
        
        if user_id not in users_db:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": False,
                    "error": f"User with ID {user_id} not found"
                }, indent=2)
            )]
        
        deleted_user = users_db.pop(user_id)
        
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "message": f"User {user_id} deleted successfully",
                "deleted_user": deleted_user
            }, indent=2)
        )]
    
    elif name == "get_hardware_inventory":
        user_id = arguments.get("user_id")
        
        if user_id not in users_db:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": False,
                    "error": f"User with ID {user_id} not found"
                }, indent=2)
            )]
        
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "user_id": user_id,
                "username": users_db[user_id]["username"],
                "hardware_inventory": users_db[user_id]["hardware_inventory"]
            }, indent=2)
        )]
    
    else:
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": False,
                "error": f"Unknown tool: {name}"
            }, indent=2)
        )]


async def main():
    """Run the server."""
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
