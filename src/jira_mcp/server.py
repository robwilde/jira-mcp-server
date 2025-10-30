#!/usr/bin/env python3
"""Jira MCP Server - Exposes Jira functionality via Model Context Protocol."""

import os
import sys
import asyncio
import logging
from typing import Any
from dotenv import load_dotenv

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .jira_client import JiraClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("jira-mcp-server")


class JiraMCPServer:
    """MCP Server for Jira integration."""

    def __init__(self):
        """Initialize the Jira MCP Server."""
        # Load environment variables
        load_dotenv()

        # Initialize MCP server
        self.server = Server("jira-mcp-server")

        # Initialize Jira client
        try:
            self.jira_client = JiraClient()
            logger.info(f"Connected to Jira: {self.jira_client.server}")
        except ValueError as e:
            logger.error(f"Failed to initialize Jira client: {e}")
            sys.exit(1)

        # Register handlers
        self._register_handlers()

    def _register_handlers(self):
        """Register MCP protocol handlers."""

        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            """List available Jira tools."""
            return [
                Tool(
                    name="get_issue",
                    description="Fetch detailed information about a Jira issue by its key (e.g., 'LXL-1')",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "issue_key": {
                                "type": "string",
                                "description": "The Jira issue key (e.g., 'LXL-1', 'PROJ-123')"
                            }
                        },
                        "required": ["issue_key"]
                    }
                ),
                Tool(
                    name="search_issues",
                    description="Search for Jira issues using JQL (Jira Query Language)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "jql": {
                                "type": "string",
                                "description": "JQL query string (e.g., 'project = LXL AND status = Open')"
                            },
                            "max_results": {
                                "type": "number",
                                "description": "Maximum number of results to return (default: 50)",
                                "default": 50
                            }
                        },
                        "required": ["jql"]
                    }
                ),
                Tool(
                    name="get_issue_comments",
                    description="Get all comments for a specific Jira issue",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "issue_key": {
                                "type": "string",
                                "description": "The Jira issue key (e.g., 'LXL-1')"
                            }
                        },
                        "required": ["issue_key"]
                    }
                ),
                Tool(
                    name="get_current_user",
                    description="Get information about the currently authenticated Jira user",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                )
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Any) -> list[TextContent]:
            """Handle tool calls."""
            try:
                if name == "get_issue":
                    issue_key = arguments.get("issue_key")
                    if not issue_key:
                        return [TextContent(
                            type="text",
                            text="Error: issue_key is required"
                        )]

                    result = self.jira_client.get_issue(issue_key)
                    return [TextContent(
                        type="text",
                        text=self._format_issue(result)
                    )]

                elif name == "search_issues":
                    jql = arguments.get("jql")
                    max_results = arguments.get("max_results", 50)

                    if not jql:
                        return [TextContent(
                            type="text",
                            text="Error: jql query is required"
                        )]

                    results = self.jira_client.search_issues(jql, max_results)
                    return [TextContent(
                        type="text",
                        text=self._format_search_results(results)
                    )]

                elif name == "get_issue_comments":
                    issue_key = arguments.get("issue_key")
                    if not issue_key:
                        return [TextContent(
                            type="text",
                            text="Error: issue_key is required"
                        )]

                    comments = self.jira_client.get_issue_comments(issue_key)
                    return [TextContent(
                        type="text",
                        text=self._format_comments(comments)
                    )]

                elif name == "get_current_user":
                    user = self.jira_client.get_current_user()
                    return [TextContent(
                        type="text",
                        text=self._format_user(user)
                    )]

                else:
                    return [TextContent(
                        type="text",
                        text=f"Error: Unknown tool '{name}'"
                    )]

            except Exception as e:
                logger.error(f"Error calling tool '{name}': {e}")
                return [TextContent(
                    type="text",
                    text=f"Error: {str(e)}"
                )]

    def _format_issue(self, issue: dict) -> str:
        """Format issue data for display."""
        lines = [
            f"# {issue['key']}: {issue['summary']}",
            "",
            f"**Status:** {issue['status']['name']}",
            f"**Type:** {issue['issuetype']['name']}",
            f"**Project:** {issue['project']['name']} ({issue['project']['key']})",
        ]

        if issue.get('priority'):
            lines.append(f"**Priority:** {issue['priority']['name']}")

        if issue.get('assignee'):
            lines.append(f"**Assignee:** {issue['assignee']['name']} ({issue['assignee']['email']})")
        else:
            lines.append("**Assignee:** Unassigned")

        if issue.get('reporter'):
            lines.append(f"**Reporter:** {issue['reporter']['name']} ({issue['reporter']['email']})")

        lines.extend([
            f"**Created:** {issue['created']}",
            f"**Updated:** {issue['updated']}",
            "",
            "## Description",
            issue['description'] or "_No description provided_"
        ])

        return "\n".join(lines)

    def _format_search_results(self, results: list) -> str:
        """Format search results for display."""
        if not results:
            return "No issues found matching the query."

        lines = [f"Found {len(results)} issue(s):", ""]

        for issue in results:
            assignee = issue['assignee'] or "Unassigned"
            lines.append(
                f"- **{issue['key']}**: {issue['summary']} "
                f"[{issue['status']}] - {issue['issuetype']} - {assignee}"
            )

        return "\n".join(lines)

    def _format_comments(self, comments: list) -> str:
        """Format comments for display."""
        if not comments:
            return "No comments found for this issue."

        lines = [f"Found {len(comments)} comment(s):", ""]

        for comment in comments:
            lines.extend([
                f"### Comment by {comment['author']['name']}",
                f"**Created:** {comment['created']}",
                "",
                comment['body'],
                "",
                "---",
                ""
            ])

        return "\n".join(lines)

    def _format_user(self, user: dict) -> str:
        """Format user information for display."""
        return "\n".join([
            f"**Username:** {user['username']}",
            f"**Display Name:** {user['displayName']}",
            f"**Email:** {user['email']}",
            f"**Account ID:** {user['accountId']}"
        ])

    async def run(self):
        """Run the MCP server."""
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )


def main():
    """Main entry point for the Jira MCP server."""
    server = JiraMCPServer()
    asyncio.run(server.run())


if __name__ == "__main__":
    main()
