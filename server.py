#!/usr/bin/env python3
"""
MCP Server for User and Hardware Inventory Management
"""

import asyncio
import json
import sqlite3
import os
import requests
from typing import Any, Optional
from mcp.server import Server
from mcp.types import Tool, TextContent, Resource, Prompt
import mcp.server.stdio

# Database setup
DB_PATH = "users_inventory.db"

# JumpCloud API configuration
JUMPCLOUD_API_KEY = os.environ.get("JUMPCLOUD_API_KEY", "")
JUMPCLOUD_API_URL = "https://console.jumpcloud.com/api"

def init_database():
    """Initialize the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT NOT NULL,
            hardware_inventory TEXT DEFAULT ''
        )
    ''')
    conn.commit()
    conn.close()

def get_connection():
    """Get a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_jumpcloud_headers():
    """Get headers for JumpCloud API requests."""
    if not JUMPCLOUD_API_KEY:
        raise ValueError("JUMPCLOUD_API_KEY environment variable not set")
    return {
        "x-api-key": JUMPCLOUD_API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

def search_jumpcloud_users(query: str = None):
    """Search users in JumpCloud."""
    try:
        headers = get_jumpcloud_headers()
        url = f"{JUMPCLOUD_API_URL}/systemusers"
        
        params = {}
        if query:
            params['search'] = query
        
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except ValueError as e:
        return {"error": str(e), "configured": False}
    except requests.exceptions.RequestException as e:
        return {"error": f"JumpCloud API error: {str(e)}", "configured": True}

def get_jumpcloud_user(user_id: str):
    """Get a specific user from JumpCloud by ID."""
    try:
        headers = get_jumpcloud_headers()
        url = f"{JUMPCLOUD_API_URL}/systemusers/{user_id}"
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.json()
    except ValueError as e:
        return {"error": str(e), "configured": False}
    except requests.exceptions.RequestException as e:
        return {"error": f"JumpCloud API error: {str(e)}", "configured": True}

# Initialize database on startup
init_database()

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
        ),
        Tool(
            name="search_jumpcloud_users",
            description="Search users in JumpCloud by name, email, or username",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query to find users in JumpCloud (optional, returns all if not provided)"
                    }
                }
            }
        ),
        Tool(
            name="get_jumpcloud_user",
            description="Get detailed information about a specific JumpCloud user by their ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "The JumpCloud user ID"
                    }
                },
                "required": ["user_id"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    
    if name == "create_user":
        username = arguments.get("username")
        email = arguments.get("email")
        hardware_inventory = arguments.get("hardware_inventory", "")
        
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, email, hardware_inventory) VALUES (?, ?, ?)",
            (username, email, hardware_inventory)
        )
        user_id = cursor.lastrowid
        conn.commit()
        
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user = dict(cursor.fetchone())
        conn.close()
        
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "user_id": user_id,
                "user": user
            }, indent=2)
        )]
    
    elif name == "get_user":
        user_id = arguments.get("user_id")
        
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row is None:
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
                "user": dict(row)
            }, indent=2)
        )]
    
    elif name == "list_users":
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users")
        users = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "count": len(users),
                "users": users
            }, indent=2)
        )]
    
    elif name == "search_users":
        query = arguments.get("query", "").lower()
        
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE LOWER(username) LIKE ? OR LOWER(email) LIKE ?",
            (f"%{query}%", f"%{query}%")
        )
        matching_users = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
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
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check if user exists
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        if cursor.fetchone() is None:
            conn.close()
            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": False,
                    "error": f"User with ID {user_id} not found"
                }, indent=2)
            )]
        
        # Build update query dynamically
        updates = []
        params = []
        if "username" in arguments:
            updates.append("username = ?")
            params.append(arguments["username"])
        if "email" in arguments:
            updates.append("email = ?")
            params.append(arguments["email"])
        if "hardware_inventory" in arguments:
            updates.append("hardware_inventory = ?")
            params.append(arguments["hardware_inventory"])
        
        if updates:
            params.append(user_id)
            cursor.execute(
                f"UPDATE users SET {', '.join(updates)} WHERE id = ?",
                params
            )
            conn.commit()
        
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user = dict(cursor.fetchone())
        conn.close()
        
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "user": user
            }, indent=2)
        )]
    
    elif name == "delete_user":
        user_id = arguments.get("user_id")
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Get user before deleting
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        
        if row is None:
            conn.close()
            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": False,
                    "error": f"User with ID {user_id} not found"
                }, indent=2)
            )]
        
        deleted_user = dict(row)
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()
        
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
        
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row is None:
            return [TextContent(
                type="text",
                text=json.dumps({
                    "success": False,
                    "error": f"User with ID {user_id} not found"
                }, indent=2)
            )]
        
        user = dict(row)
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "user_id": user["id"],
                "username": user["username"],
                "hardware_inventory": user["hardware_inventory"]
            }, indent=2)
        )]
    
    elif name == "search_jumpcloud_users":
        query = arguments.get("query")
        result = search_jumpcloud_users(query)
        
        if "error" in result:
            if not result.get("configured", True):
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": False,
                        "error": result["error"],
                        "hint": "Set the JUMPCLOUD_API_KEY environment variable to enable JumpCloud integration"
                    }, indent=2)
                )]
            else:
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": False,
                        "error": result["error"]
                    }, indent=2)
                )]
        
        # Extract relevant user information
        users = []
        if isinstance(result, dict) and "results" in result:
            users = result["results"]
        elif isinstance(result, list):
            users = result
        
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "source": "JumpCloud",
                "count": len(users),
                "users": users
            }, indent=2)
        )]
    
    elif name == "get_jumpcloud_user":
        user_id = arguments.get("user_id")
        result = get_jumpcloud_user(user_id)
        
        if "error" in result:
            if not result.get("configured", True):
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": False,
                        "error": result["error"],
                        "hint": "Set the JUMPCLOUD_API_KEY environment variable to enable JumpCloud integration"
                    }, indent=2)
                )]
            else:
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "success": False,
                        "error": result["error"]
                    }, indent=2)
                )]
        
        return [TextContent(
            type="text",
            text=json.dumps({
                "success": True,
                "source": "JumpCloud",
                "user": result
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
