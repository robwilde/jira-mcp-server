#!/usr/bin/env python3
"""Test Jira API connection and authentication."""

import os
import sys
import base64
import json
from urllib.parse import urljoin
from dotenv import load_dotenv
import httpx


def _extract_text_from_adf(adf_content: dict) -> str:
    """Extract plain text from Atlassian Document Format.

    Args:
        adf_content: ADF content dict

    Returns:
        Extracted text string
    """
    text_parts = []

    def extract_from_node(node):
        if isinstance(node, dict):
            if node.get('type') == 'text':
                text_parts.append(node.get('text', ''))
            if 'content' in node:
                for child in node['content']:
                    extract_from_node(child)
        elif isinstance(node, list):
            for item in node:
                extract_from_node(item)

    extract_from_node(adf_content)
    return ' '.join(text_parts)


def test_authentication(jira_host: str, auth_header: str) -> dict:
    """Test authentication by fetching current user details.

    Args:
        jira_host: Full Jira instance URL
        auth_header: Basic auth header value

    Returns:
        User data dict if successful

    Raises:
        httpx.HTTPError: If authentication fails
    """
    url = urljoin(jira_host, '/rest/api/3/myself')
    headers = {
        'Authorization': f'Basic {auth_header}',
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    }

    print('\n✓ Test 1: Authentication Test')
    print(f'  GET {url}')

    response = httpx.get(url, headers=headers)

    if response.status_code == 200:
        user = response.json()
        print(f'  ✓ Success! Authenticated as: {user["displayName"]} ({user["emailAddress"]})')
        return user
    else:
        print(f'  ✗ Failed with status: {response.status_code}')
        print(f'  Response: {response.text}')
        raise httpx.HTTPError(f'Authentication failed: {response.status_code}')


def test_get_issue(jira_host: str, auth_header: str, issue_key: str) -> dict:
    """Test fetching issue details.

    Args:
        jira_host: Full Jira instance URL
        auth_header: Basic auth header value
        issue_key: Jira issue key (e.g., 'LXL-1')

    Returns:
        Issue data dict if successful

    Raises:
        httpx.HTTPError: If request fails
    """
    url = urljoin(jira_host, f'/rest/api/3/issue/{issue_key}')
    headers = {
        'Authorization': f'Basic {auth_header}',
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    }

    print(f'\n✓ Test 2: Get Issue Details ({issue_key})')
    print(f'  GET {url}')

    response = httpx.get(url, headers=headers)

    if response.status_code == 200:
        issue = response.json()
        print(f'  ✓ Success! Retrieved issue: {issue["key"]}')
        print(f'  Summary: {issue["fields"]["summary"]}')
        print(f'  Status: {issue["fields"]["status"]["name"]}')
        print(f'  Type: {issue["fields"]["issuetype"]["name"]}')
        assignee = issue["fields"].get("assignee")
        assignee_name = assignee["displayName"] if assignee else "Unassigned"
        print(f'  Assignee: {assignee_name}')

        # Display description
        description = issue["fields"].get("description")
        if description:
            # Handle ADF format (dict) or plain text (str)
            if isinstance(description, dict):
                desc_text = _extract_text_from_adf(description)
            else:
                desc_text = str(description)

            if desc_text:
                preview = desc_text[:100] + "..." if len(desc_text) > 100 else desc_text
                print(f'  Description: {preview}')
            else:
                print('  Description: (Empty)')
        else:
            print('  Description: (No description)')

        return issue
    else:
        print(f'  ✗ Failed with status: {response.status_code}')
        print(f'  Response: {response.text}')
        raise httpx.HTTPError(f'Failed to get issue: {response.status_code}')


def test_get_issue_comments(jira_host: str, auth_header: str, issue_key: str) -> list:
    """Test fetching issue comments.

    Args:
        jira_host: Full Jira instance URL
        auth_header: Basic auth header value
        issue_key: Jira issue key (e.g., 'LXL-1')

    Returns:
        List of comments if successful

    Raises:
        httpx.HTTPError: If request fails
    """
    url = urljoin(jira_host, f'/rest/api/3/issue/{issue_key}/comment')
    headers = {
        'Authorization': f'Basic {auth_header}',
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    }

    print(f'\n✓ Test 3: Get Issue Comments ({issue_key})')
    print(f'  GET {url}')

    response = httpx.get(url, headers=headers)

    if response.status_code == 200:
        data = response.json()
        comments = data.get('comments', [])
        print(f'  ✓ Success! Found {len(comments)} comment(s)')

        if comments:
            for i, comment in enumerate(comments[:3], 1):  # Show first 3 comments
                author = comment.get('author', {}).get('displayName', 'Unknown')
                body = comment.get('body', '')
                created = comment.get('created', '')

                # Extract text from body if it's in Atlassian Document Format
                if isinstance(body, dict):
                    # Try to extract text from ADF format
                    body_text = _extract_text_from_adf(body)
                else:
                    body_text = str(body)

                preview = body_text[:80] + "..." if len(body_text) > 80 else body_text
                print(f'    Comment {i}: by {author} at {created}')
                print(f'    {preview}')
        else:
            print('    (No comments on this issue)')

        return comments
    else:
        print(f'  ✗ Failed with status: {response.status_code}')
        print(f'  Response: {response.text}')
        raise httpx.HTTPError(f'Failed to get comments: {response.status_code}')


def main():
    """Run Jira API connection tests."""
    # Load environment variables
    load_dotenv()

    jira_host = os.getenv('JIRA_HOST')
    jira_email = os.getenv('JIRA_EMAIL')
    jira_api_token = os.getenv('JIRA_API_TOKEN')

    if not all([jira_host, jira_email, jira_api_token]):
        print('✗ Error: Missing required environment variables')
        print('  Please ensure .env file contains:')
        print('  - JIRA_HOST')
        print('  - JIRA_EMAIL')
        print('  - JIRA_API_TOKEN')
        sys.exit(1)

    # Create Basic Auth token
    auth_string = f'{jira_email}:{jira_api_token}'
    auth_bytes = auth_string.encode('utf-8')
    auth_header = base64.b64encode(auth_bytes).decode('utf-8')

    print('Testing Jira API Connection...')
    print(f'Host: {jira_host}')
    print(f'Email: {jira_email}')
    print('---')

    try:
        # Test authentication
        test_authentication(jira_host, auth_header)

        # Test getting an issue (use command line arg or default to LXL-1)
        issue_key = sys.argv[1] if len(sys.argv) > 1 else 'LXL-1'
        test_get_issue(jira_host, auth_header, issue_key)

        # Test getting issue comments
        test_get_issue_comments(jira_host, auth_header, issue_key)

        print('\n✓ All tests passed!')
        print('\nYou can now proceed with building the MCP server.')
    except httpx.HTTPError as error:
        print(f'\n✗ Tests failed: {error}')
        sys.exit(1)
    except Exception as error:
        print(f'\n✗ Unexpected error: {error}')
        sys.exit(1)


if __name__ == '__main__':
    main()
