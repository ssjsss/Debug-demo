"""Main application entry point for demo service.

This module provides a CLI to interact with the user service
and trigger various bugs for testing agentfix.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import traceback

from demo_service.service import UserService


def setup_logging(verbose: bool = False) -> None:
    """Configure logging for the application."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        stream=sys.stderr,
    )


def cmd_list_users(args: argparse.Namespace) -> int:
    """List all users command."""
    service = UserService()
    result = service.list_users()
    
    if not result.success:
        print(f"Error: {result.error}", file=sys.stderr)
        return 1
    
    print(json.dumps([u.model_dump() for u in result.data], indent=2))
    return 0


def cmd_get_user(args: argparse.Namespace) -> int:
    """Get a single user by ID command."""
    service = UserService()
    result = service.get_user(args.user_id)
    
    if not result.success:
        print(f"Error: {result.error}", file=sys.stderr)
        return 1
    
    print(result.data.model_dump_json(indent=2))
    return 0


def cmd_create_user(args: argparse.Namespace) -> int:
    """Create a new user command."""
    from demo_service.models import CreateUserRequest
    
    service = UserService()
    request = CreateUserRequest(
        name=args.name,
        email=args.email,
        role=args.role or "user",
    )
    
    result = service.create_user(request)
    
    if not result.success:
        print(f"Error: {result.error}", file=sys.stderr)
        return 1
    
    print(f"Created user: {result.data.model_dump_json()}")
    return 0


# ==================== Bug Trigger Commands ====================

def trigger_keyerror_bug(user_id: int = 1) -> int:
    """Trigger BUG #1: KeyError in repository.get_user_by_id.

    This bug occurs because the code uses 'user_id' attribute instead of 'id'
    when iterating over User objects.
    """
    print(f"[BUG TRIGGER] Triggering KeyError/AttributeError in get_user_by_id (user_id={user_id})")
    print("-" * 60)
    
    from demo_service.repository import UserRepository
    
    repo = UserRepository()
    try:
        user = repo.get_user_by_id(user_id)
        if user is not None:
            print(f"Got user: {user}")
        else:
            print("User not found")
    except Exception as e:
        traceback.print_exc()
        return 1
    
    return 0


def trigger_attribute_error_bug(user_id: int = 1) -> int:
    """Trigger BUG #2: AttributeError in repository.get_user_email_domain.

    This bug occurs because the code accesses 'email_address' instead of 'email'.
    """
    print(f"[BUG TRIGGER] Triggering AttributeError in get_user_email_domain (user_id={user_id})")
    print("-" * 60)
    
    from demo_service.repository import UserRepository
    
    repo = UserRepository()
    try:
        domain = repo.get_user_email_domain(user_id)
        if domain is not None:
            print(f"Email domain: {domain}")
        else:
            print("User not found or no email")
    except Exception as e:
        traceback.print_exc()
        return 1
    
    return 0


def trigger_type_error_bug(user_id: int = 1) -> int:
    """Trigger BUG #3: TypeError in repository.compute_user_score.

    This bug occurs because the code tries to concatenate int with string.
    """
    print(f"[BUG TRIGGER] Triggering TypeError in compute_user_score (user_id={user_id})")
    print("-" * 60)
    
    from demo_service.repository import UserRepository
    
    repo = UserRepository()
    try:
        score = repo.compute_user_score(user_id)
        print(f"Score: {score}")
    except Exception as e:
        traceback.print_exc()
        return 1
    
    return 0


def trigger_import_error_bug(user_id: int = 1) -> int:
    """Trigger BUG #4: ImportError/ModuleNotFoundError.

    This bug occurs because the code imports a non-existent module.
    """
    print(f"[BUG TRIGGER] Triggering ImportError in get_user_with_permissions (user_id={user_id})")
    print("-" * 60)
    
    from demo_service.repository import UserRepository
    
    repo = UserRepository()
    try:
        data = repo.get_user_with_permissions(user_id)
        print(f"Result: {json.dumps(data, indent=2, default=str)}")
    except Exception as e:
        traceback.print_exc()
        return 1
    
    return 0


def trigger_nonetype_bug(user_id: int = 3, key: str = "theme") -> int:
    """Trigger BUG #5: NoneType error in repository.get_user_preference.

    This bug occurs because the code doesn't handle empty/None preferences properly.
    """
    print(f"[BUG TRIGGER] Triggering NoneType error in get_user_preference (user_id={user_id}, key='{key}')")
    print("-" * 60)
    
    from demo_service.repository import UserRepository
    
    repo = UserRepository()
    try:
        value = repo.get_user_preference(user_id, key)
        if value is not None:
            print(f"Preference value: {value}")
        else:
            print("Preference not found")
    except Exception as e:
        traceback.print_exc()
        return 1
    
    return 0


def generate_incident_log(bug_type: str, output_file: str | None = None) -> str:
    """Generate a realistic incident log file for testing agentfix.

    Args:
        bug_type: Type of bug to simulate (keyerror, attribute_error, type_error, 
                  import_error, nonetype).
        output_file: Path to write the log file. If None, returns the log content.

    Returns:
        The generated log content.
    """
    
    logs = {
        "keyerror": f"""2026-04-15 14:25:01,123 - INFO - Starting request handling
2026-04-15 14:25:01,124 - INFO - Fetching user with id=1
2026-04-15 14:25:01,125 - ERROR - Exception occurred during request processing
Traceback (most recent call last):
  File "src/demo_service/repository.py", line 42, in get_user_by_id
    if user.user_id == user_id:  # type: ignore[attr-defined]
       ^^^^^^^^^^^^
AttributeError: 'User' object has no attribute 'user_id'

During handling of the above exception, another exception occurred:

Traceback (most recent call last):
  File "src/demo_service/app.py", line 95, in handle_request
    user = repo.get_user_by_id(user_id)
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "src/demo_service/repository.py", line 44, in get_user_by_id
    return None
2026-04-15 14:25:01,126 - INFO - Request completed with status 404""",

        "attribute_error": f"""2026-04-15 14:26:02,456 - INFO - Processing email domain query
2026-04-15 14:26:02,457 - INFO - Fetching user with id=1
2026-04-15 14:26:02,458 - ERROR - Failed to extract email domain
Traceback (most recent call last):
  File "src/demo_service/repository.py", line 62, in get_user_email_domain
    return user.email_address.split("@")[1]  # type: ignore[attr-defined]
           ^^^^^^^^^^^^^^^^
AttributeError: 'User' object has no attribute 'email_address'
2026-04-15 14:26:02,459 - INFO - Request failed with status 500""",

        "type_error": f"""2026-04-15 14:27:03,789 - INFO - Computing user score
2026-04-15 14:27:03,790 - INFO - Fetching user with id=1
2026-04-15 14:27:03,791 - ERROR - Score computation failed
Traceback (most recent call last):
  File "src/demo_service/repository.py", line 80, in compute_user_score
    score = user_id + "bonus_points"  # type: ignore[operator]
           ~~~~~~~~^~~~~~~~~~~~~~~~~~
TypeError: unsupported operand type(s) for +: 'int' and 'str'
2026-04-15 14:27:03,792 - INFO - Request failed with status 500""",

        "import_error": f"""2026-04-15 14:28:04,012 - INFO - Loading user permissions
2026-04-15 14:28:04,013 - INFO - Fetching user with id=1
2026-04-15 14:28:04,014 - ERROR - Permission loading failed
Traceback (most recent call last):
  File "src/demo_service/repository.py", line 96, in get_user_with_permissions
    from demo_service.permissions import load_permissions  # type: ignore[attr-defined]
ModuleNotFoundError: No module named 'demo_service.permissions'
2026-04-15 14:28:04,015 - INFO - Request failed with status 500""",

        "nonetype": f"""2026-04-15 14:29:05,345 - INFO - Loading user preference
2026-04-15 14:29:05,346 - INFO - Fetching profile for user 3
2026-04-15 14:29:05,347 - ERROR - Preference lookup failed
Traceback (most recent call last):
  File "src/demo_service/repository.py", line 110, in get_user_preference
    return profile.preferences[key]  # type: ignore[index]
           ^^^^^^^^^^^^^^^^^^
TypeError: 'NoneType' object is not subscriptable
2026-04-15 14:29:05,348 - INFO - Request failed with status 500""",
    }
    
    log_content = logs.get(bug_type, "")
    
    if output_file:
        with open(output_file, "w") as f:
            f.write(log_content)
        print(f"Incident log written to: {output_file}")
    
    return log_content


def main(argv: list[str] | None = None) -> int:
    """Main entry point for the demo service CLI."""
    parser = argparse.ArgumentParser(
        description="Demo User Service - Test project for agentfix",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m demo_service list-users
  python -m demo_service get-user --id 1
  python -m demo_service create-user --name "Test" --email "test@example.com"
  
Bug triggers (for agentfix testing):
  python -m demo_service trigger --bug keyerror
  python -m demo_service trigger --bug attribute-error
  python -m demo_service trigger --bug type-error
  python -m demo_service trigger --bug import-error
  python -m demo_service trigger --bug nonetype
  
Log generation:
  python -m demo_service generate-log --bug-type attribute-error --output incident.log
        """,
    )
    
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose logging")
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # List users command
    subparsers.add_parser("list-users", help="List all users")
    
    # Get user command
    get_parser = subparsers.add_parser("get-user", help="Get a user by ID")
    get_parser.add_argument("--id", dest="user_id", type=int, required=True, help="User ID")
    
    # Create user command
    create_parser = subparsers.add_parser("create-user", help="Create a new user")
    create_parser.add_argument("--name", required=True, help="User name")
    create_parser.add_argument("--email", required=True, help="User email")
    create_parser.add_argument("--role", default="user", help="User role (default: user)")
    
    # Trigger bug command
    trigger_parser = subparsers.add_parser("trigger", help="Trigger a specific bug")
    trigger_parser.add_argument(
        "--bug",
        required=True,
        choices=["keyerror", "attribute-error", "type-error", "import-error", "nonetype"],
        help="Type of bug to trigger",
    )
    trigger_parser.add_argument("--user-id", type=int, default=1, help="User ID for the operation")
    trigger_parser.add_argument("--key", default="theme", help="Preference key (for nonetype bug)")
    
    # Generate log command
    log_parser = subparsers.add_parser("generate-log", help="Generate an incident log file")
    log_parser.add_argument(
        "--bug-type",
        required=True,
        choices=["keyerror", "attribute_error", "type_error", "import_error", "nonetype"],
        help="Type of bug to generate log for",
    )
    log_parser.add_argument("--output", "-o", default="incident.log", help="Output file path")
    
    args = parser.parse_args(argv)
    setup_logging(args.verbose)
    
    if args.command == "list-users":
        return cmd_list_users(args)
    
    elif args.command == "get-user":
        return cmd_get_user(args)
    
    elif args.command == "create-user":
        return cmd_create_user(args)
    
    elif args.command == "trigger":
        bug_handlers = {
            "keyerror": lambda: trigger_keyerror_bug(args.user_id),
            "attribute-error": lambda: trigger_attribute_error_bug(args.user_id),
            "type-error": lambda: trigger_type_error_bug(args.user_id),
            "import-error": lambda: trigger_import_error_bug(args.user_id),
            "nonetype": lambda: trigger_nonetype_bug(args.user_id, args.key),
        }
        
        handler = bug_handlers.get(args.bug)
        if handler:
            return handler()
        else:
            print(f"Unknown bug type: {args.bug}", file=sys.stderr)
            return 1
    
    elif args.command == "generate-log":
        generate_incident_log(args.bug_type, args.output)
        return 0
    
    else:
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(main())
