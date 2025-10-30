#!/usr/bin/env python3
"""
Standalone Jira MCP Server for Claude Code
Single-file version that can be run directly without package installation
"""

import asyncio
import os
import sys
from typing import Any, Dict, List
from dotenv import load_dotenv

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from jira import JIRA
from jira.exceptions import JIRAError


# Load environment variables from the.env file if it exists
load_dotenv()

class JiraClient:
    """Wrapper for Jira API operations."""

    def __init__(self):
        """Initialize Jira client with credentials from environment."""
        self.server = os.getenv("JIRA_HOST")
        self.email = os.getenv("JIRA_EMAIL")
        self.api_token = os.getenv("JIRA_API_TOKEN")

        if not all([self.server, self.email, self.api_token]):
            raise ValueError(
                "Missing Jira credentials. Please set JIRA_HOST, JIRA_EMAIL, "
                "and JIRA_API_TOKEN environment variables."
            )

        # Initialize JIRA client
        self.jira = JIRA(
            server=self.server,
            basic_auth=(self.email, self.api_token)
        )

    def get_issue(self, issue_key: str) -> Dict[str, Any]:
        """Fetch detailed information about a Jira issue."""
        try:
            issue = self.jira.issue(issue_key)

            return {
                "key": issue.key,
                "id": issue.id,
                "summary": issue.fields.summary,
                "description": issue.fields.description or "",
                "status": {
                    "name": issue.fields.status.name,
                    "id": issue.fields.status.id
                },
                "assignee": {
                    "name": issue.fields.assignee.displayName,
                    "email": issue.fields.assignee.emailAddress
                } if issue.fields.assignee else None,
                "reporter": {
                    "name": issue.fields.reporter.displayName,
                    "email": issue.fields.reporter.emailAddress
                } if issue.fields.reporter else None,
                "priority": {
                    "name": issue.fields.priority.name,
                    "id": issue.fields.priority.id
                } if issue.fields.priority else None,
                "issuetype": {
                    "name": issue.fields.issuetype.name,
                    "id": issue.fields.issuetype.id
                },
                "created": issue.fields.created,
                "updated": issue.fields.updated,
                "project": {
                    "key": issue.fields.project.key,
                    "name": issue.fields.project.name
                }
            }
        except JIRAError as e:
            raise JIRAError(f"Failed to fetch issue {issue_key}: {str(e)}")

    def search_issues(self, jql: str, max_results: int = 50) -> List[Dict[str, Any]]:
        """Search for issues using JQL."""
        try:
            issues = self.jira.search_issues(
                jql_str=jql,
                maxResults=max_results,
                fields="key,summary,status,assignee,issuetype"
            )

            results = []
            for issue in issues:
                results.append({
                    "key": issue.key,
                    "summary": issue.fields.summary,
                    "status": issue.fields.status.name,
                    "assignee": issue.fields.assignee.displayName if issue.fields.assignee else None,
                    "issuetype": issue.fields.issuetype.name
                })

            return results
        except JIRAError as e:
            raise JIRAError(f"Failed to search issues: {str(e)}")

    def get_issue_comments(self, issue_key: str) -> List[Dict[str, Any]]:
        """Get all comments for an issue."""
        try:
            issue = self.jira.issue(issue_key)
            comments = []

            for comment in issue.fields.comment.comments:
                comments.append({
                    "id": comment.id,
                    "author": {
                        "name": comment.author.displayName,
                        "email": comment.author.emailAddress
                    },
                    "body": comment.body,
                    "created": comment.created,
                    "updated": comment.updated
                })

            return comments
        except JIRAError as e:
            raise JIRAError(f"Failed to fetch comments for {issue_key}: {str(e)}")

    def get_current_user(self) -> Dict[str, Any]:
        """Get information about the currently authenticated user."""
        try:
            user = self.jira.current_user()
            myself = self.jira.myself()

            return {
                "username": user,
                "email": myself["emailAddress"],
                "displayName": myself["displayName"],
                "accountId": myself["accountId"]
            }
        except JIRAError as e:
            raise JIRAError(f"Failed to fetch current user: {str(e)}")


# Create a server instance
server = Server("jira-mcp-server")

# Initialize Jira client (will be set in main)
jira_client: JiraClient = None


@server.list_tools()
async def handle_list_tools() -> list[Tool]:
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


@server.call_tool()
async def handle_call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    global jira_client

    try:
        if name == "get_issue":
            issue_key = arguments.get("issue_key")
            if not issue_key:
                return [TextContent(
                    type="text",
                    text="Error: issue_key is required"
                )]

            result = jira_client.get_issue(issue_key)
            return [TextContent(
                type="text",
                text=format_issue(result)
            )]

        elif name == "search_issues":
            jql = arguments.get("jql")
            max_results = arguments.get("max_results", 50)

            if not jql:
                return [TextContent(
                    type="text",
                    text="Error: jql query is required"
                )]

            results = jira_client.search_issues(jql, max_results)
            return [TextContent(
                type="text",
                text=format_search_results(results)
            )]

        elif name == "get_issue_comments":
            issue_key = arguments.get("issue_key")
            if not issue_key:
                return [TextContent(
                    type="text",
                    text="Error: issue_key is required"
                )]

            comments = jira_client.get_issue_comments(issue_key)
            return [TextContent(
                type="text",
                text=format_comments(comments)
            )]

        elif name == "get_current_user":
            user = jira_client.get_current_user()
            return [TextContent(
                type="text",
                text=format_user(user)
            )]

        else:
            return [TextContent(
                type="text",
                text=f"Error: Unknown tool '{name}'"
            )]

    except Exception as e:
        return [TextContent(
            type="text",
            text=f"Error: {str(e)}"
        )]


def format_issue(issue: dict) -> str:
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


def format_search_results(results: list) -> str:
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


def format_comments(comments: list) -> str:
    """Format comments for display."""
    if not comments:
        return "No comments found for this issue."

    lines = [f"Found {len(comments)} comment(s):", ""]

    for comment in comments:
        lines.extend([
            f"### Comment by {comment['author']['name']}",
            f"**Created:** {comment['created']}",
            "",
            str(comment['body']),
            "",
            "---",
            ""
        ])

    return "\n".join(lines)


def format_user(user: dict) -> str:
    """Format user information for display."""
    return "\n".join([
        f"**Username:** {user['username']}",
        f"**Display Name:** {user['displayName']}",
        f"**Email:** {user['email']}",
        f"**Account ID:** {user['accountId']}"
    ])


async def main():
    """Main entry point for the MCP server."""
    global jira_client

    try:
        # Initialize Jira client
        jira_client = JiraClient()
        print(f"INFO:jira-mcp-server:Connected to Jira: {jira_client.server}", file=sys.stderr)
    except Exception as e:
        print(f"ERROR:jira-mcp-server:Failed to initialize: {e}", file=sys.stderr)
        sys.exit(1)

    # Start MCP server
    async with stdio_server() as streams:
        await server.run(
            streams[0],
            streams[1],
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
