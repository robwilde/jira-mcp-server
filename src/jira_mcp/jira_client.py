"""Jira API client wrapper for MCP server."""

import os
from typing import Optional, Dict, Any, List
from jira import JIRA
from jira.exceptions import JIRAError


class JiraClient:
    """Wrapper for Jira API operations."""

    def __init__(
        self,
        server: Optional[str] = None,
        email: Optional[str] = None,
        api_token: Optional[str] = None
    ):
        """Initialize Jira client with credentials.

        Args:
            server: Jira instance URL (defaults to JIRA_HOST env var)
            email: Jira account email (defaults to JIRA_EMAIL env var)
            api_token: Jira API token (defaults to JIRA_API_TOKEN env var)

        Raises:
            ValueError: If required credentials are missing
        """
        self.server = server or os.getenv("JIRA_HOST")
        self.email = email or os.getenv("JIRA_EMAIL")
        self.api_token = api_token or os.getenv("JIRA_API_TOKEN")

        if not all([self.server, self.email, self.api_token]):
            raise ValueError(
                "Missing Jira credentials. Please provide server, email, and api_token "
                "or set JIRA_HOST, JIRA_EMAIL, and JIRA_API_TOKEN environment variables."
            )

        # Initialize JIRA client with Basic Auth
        self.jira = JIRA(
            server=self.server,
            basic_auth=(self.email, self.api_token)
        )

    def get_issue(self, issue_key: str) -> Dict[str, Any]:
        """Fetch detailed information about a Jira issue.

        Args:
            issue_key: Jira issue key (e.g., 'LXL-1')

        Returns:
            Dictionary containing issue details including
                - key: Issue key
                - summary: Issue summary
                - description: Issue description
                - status: Current status
                - assignee: Assigned user
                - reporter: Reporter user
                - priority: Priority level
                - issuetype: Type of issue
                - created: Creation timestamp
                - updated: Last update timestamp

        Raises:
            JIRAError: If an issue is not found or an API request fails
        """
        try:
            issue = self.jira.issue(issue_key)

            # Extract relevant fields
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
                    "email": getattr(issue.fields.assignee, 'emailAddress', None)
                } if issue.fields.assignee else None,
                "reporter": {
                    "name": issue.fields.reporter.displayName,
                    "email": getattr(issue.fields.reporter, 'emailAddress', None)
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

    def search_issues(
        self,
        jql: str,
        max_results: int = 50,
        fields: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Search for issues using JQL (Jira Query Language).

        Args:
            jql: JQL query string
            max_results: Maximum number of results to return
            fields: List of fields to include (defaults to key, summary, status)

        Returns:
            List of issue dictionaries

        Raises:
            JIRAError: If search fails
        """
        if fields is None:
            fields = ["key", "summary", "status", "assignee", "issuetype"]

        try:
            issues = self.jira.search_issues(
                jql_str=jql,
                maxResults=max_results,
                fields=",".join(fields)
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
        """Get all comments for an issue.

        Args:
            issue_key: Jira issue key

        Returns:
            List of comment dictionaries with author, body, and created timestamp

        Raises:
            JIRAError: If request fails
        """
        try:
            issue = self.jira.issue(issue_key)
            comments = []

            for comment in issue.fields.comment.comments:
                comments.append({
                    "id": comment.id,
                    "author": {
                        "name": comment.author.displayName,
                        "email": getattr(comment.author, 'emailAddress', None)
                    },
                    "body": comment.body,
                    "created": comment.created,
                    "updated": comment.updated
                })

            return comments
        except JIRAError as e:
            raise JIRAError(f"Failed to fetch comments for {issue_key}: {str(e)}")

    def get_current_user(self) -> Dict[str, Any]:
        """Get information about the currently authenticated user.

        Returns:
            Dictionary containing user information

        Raises:
            JIRAError: If authentication fails
        """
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
