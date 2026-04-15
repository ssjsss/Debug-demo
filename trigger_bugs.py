#!/usr/bin/env python3
"""Convenience script to trigger bugs and generate incident logs for agentfix testing."""

import argparse
import os
import subprocess
import sys


def run_command(cmd: list[str], description: str) -> int:
    """Run a command and print the result."""
    print(f"\n{'='*60}")
    print(f"  {description}")
    print(f"{'='*60}\n")
    
    result = subprocess.run(cmd)
    return result.returncode


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Bug trigger and log generation helper for agentfix demo",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Trigger all bugs and generate logs
  python trigger_bugs.py --all
  
  # Generate logs only (for agentfix analyze/run)
  python trigger_bugs.py --generate-logs
  
  # Trigger specific bug
  python trigger_bugs.py --bug attribute-error
        """,
    )
    
    parser.add_argument(
        "--all",
        action="store_true",
        help="Trigger all bugs and generate all log files",
    )
    
    parser.add_argument(
        "--generate-logs",
        action="store_true",
        help="Only generate incident log files without triggering bugs",
    )
    
    parser.add_argument(
        "--bug",
        choices=["keyerror", "attribute-error", "type-error", "import-error", "nonetype"],
        help="Trigger a specific bug type",
    )
    
    parser.add_argument(
        "--output-dir",
        default="incident_logs",
        help="Directory to store generated log files (default: incident_logs)",
    )
    
    args = parser.parse_args()
    
    # Ensure we're running from the project root
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Create output directory
    if args.generate_logs or args.all:
        os.makedirs(args.output_dir, exist_ok=True)
    
    if args.all or args.bug:
        bug_types = [args.bug] if args.bug else [
            "keyerror", "attribute-error", "type-error", "import-error", "nonetype"
        ]
        
        exit_code = 0
        for bug in bug_types:
            cmd = [sys.executable, "-m", "demo_service.app", "trigger", "--bug", bug]
            code = run_command(cmd, f"Triggering: {bug}")
            exit_code = max(exit_code, code)
        
        if not args.generate_logs:
            return exit_code
    
    if args.generate_logs or args.all:
        bug_types = ["keyerror", "attribute_error", "type_error", "import_error", "nonetype"]
        bug_names = ["keyerror", "attribute-error", "type-error", "import-error", "nonetype"]
        
        print(f"\n{'='*60}")
        print(f"  Generating Incident Logs")
        print(f"{'='*60}\n")
        
        for bug, name in zip(bug_types, bug_names):
            output_file = os.path.join(args.output_dir, f"{name}-incident.log")
            cmd = [
                sys.executable, "-m", "demo_service.app",
                "generate-log", "--bug-type", bug, "--output", output_file,
            ]
            run_command(cmd, f"Generating: {output_file}")
        
        print(f"\n{'='*60}")
        print(f"  Log files generated in: {args.output_dir}/")
        print(f"{'='*60}\n")
        print("Usage with agentfix:")
        print(f"  agentfix run --repo . --log-file {args.output_dir}/attribute-error-incident.log --base-branch main")
        print()
        print("Available log files:")
        for name in bug_names:
            print(f"  - {args.output_dir}/{name}-incident.log ({name})")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
