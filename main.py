#!/usr/bin/env python3
"""
Integration Gap Validator for Agent Toolchains

This tool automatically assesses, tests, and reports which tool integrations
in an agent's stack are underperforming or failing. It helps agent builders
identify and fix bottleneck integrations.
"""

import argparse
import json
import os
import sys
from typing import Dict, List, Optional


def load_toolchain(toolchain_path: str) -> Dict:
    """
    Load toolchain data from a JSON file.

    Args:
        toolchain_path: Path to JSON file containing toolchain configuration

    Returns:
        Dict containing toolchain data

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file is not valid JSON or missing required structure
    """
    if not os.path.exists(toolchain_path):
        raise FileNotFoundError(f"Toolchain file not found: {toolchain_path}")

    try:
        with open(toolchain_path, 'r') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in toolchain file: {e}")

    if 'tools' not in data:
        raise ValueError("Toolchain JSON must contain a 'tools' key")

    return data


def analyze_tool_performance(tool_name: str, tool_data: Dict) -> Dict:
    """
    Analyze a single tool's performance based on metrics.

    Args:
        tool_name: Name of the tool
        tool_data: Dictionary containing tool metrics and path

    Returns:
        Dict with analysis results including status and issues
    """
    result = {
        'tool': tool_name,
        'path': tool_data.get('path', 'unknown'),
        'healthy': True,
        'issues': [],
        'metrics': {
            'success_rate': tool_data.get('success_rate', 100.0),
            'response_time': tool_data.get('response_time', 0.0),
            'error_rate': tool_data.get('error_rate', 0.0)
        }
    }

    # Check performance thresholds
    success_rate = result['metrics']['success_rate']
    response_time = result['metrics']['response_time']
    error_rate = result['metrics']['error_rate']

    if success_rate < 90.0:
        result['healthy'] = False
        result['issues'].append(f"Low success rate: {success_rate}% (threshold: 90%)")
    if response_time > 500.0:
        result['healthy'] = False
        result['issues'].append(f"High response time: {response_time}ms (threshold: 500ms)")
    if error_rate > 5.0:
        result['healthy'] = False
        result['issues'].append(f"High error rate: {error_rate}% (threshold: 5%)")

    # Check if path exists (only if it's a string and not marked as 'unknown')
    path = result['path']
    if path != 'unknown' and isinstance(path, str) and not os.path.exists(path):
        result['healthy'] = False
        result['issues'].append(f"Path does not exist: {path}")

    return result


def analyze_toolchain(toolchain_data: Dict) -> Dict:
    """
    Analyze all tools in a toolchain.

    Args:
        toolchain_data: Dictionary containing toolchain configuration

    Returns:
        Dict with complete analysis results
    """
    results = {
        'toolchain': toolchain_data.get('name', 'unnamed_toolchain'),
        'tools': {},
        'summary': {
            'total_tools': 0,
            'healthy_integrations': 0,
            'unhealthy_integrations': 0,
            'bottlenecks': []
        }
    }

    for tool_name, tool_data in toolchain_data.get('tools', {}).items():
        analysis = analyze_tool_performance(tool_name, tool_data)
        results['tools'][tool_name] = analysis
        results['summary']['total_tools'] += 1

        if analysis['healthy']:
            results['summary']['healthy_integrations'] += 1
        else:
            results['summary']['unhealthy_integrations'] += 1
            results['summary']['bottlenecks'].append({
                'tool': tool_name,
                'issues': analysis['issues']
            })

    return results


def generate_report(results: Dict, output_path: Optional[str] = None) -> str:
    """
    Generate a human-readable report from analysis results.

    Args:
        results: Analysis results from analyze_toolchain()
        output_path: Optional path to save the report

    Returns:
        Report as a string, or message about where report was saved
    """
    report_lines = [
        f"Integration Gap Analysis Report for {results['toolchain']}",
        "=" * 60,
        f"Total Tools: {results['summary']['total_tools']}",
        f"Healthy Integrations: {results['summary']['healthy_integrations']}",
        f"Unhealthy Integrations: {results['summary']['unhealthy_integrations']}",
        ""
    ]

    if results['summary']['bottlenecks']:
        report_lines.append("Bottlenecks Identified:")
        for bottleneck in results['summary']['bottlenecks']:
            report_lines.append(f"  - {bottleneck['tool']}:")
            for issue in bottleneck['issues']:
                report_lines.append(f"      * {issue}")
    else:
        report_lines.append("Bottlenecks Identified: None")

    report_lines.append("\nDetailed Tool Analysis:")
    for tool_name, tool_data in results['tools'].items():
        status = "HEALTHY" if tool_data['healthy'] else "UNHEALTHY"
        report_lines.append(f"\n{tool_name} ({status})")
        report_lines.append(f"  Path: {tool_data['path']}")
        report_lines.append(f"  Success Rate: {tool_data['metrics']['success_rate']}%")
        report_lines.append(f"  Response Time: {tool_data['metrics']['response_time']}ms")
        report_lines.append(f"  Error Rate: {tool_data['metrics']['error_rate']}%")
        if tool_data['issues']:
            report_lines.append("  Issues:")
            for issue in tool_data['issues']:
                report_lines.append(f"    - {issue}")

    report = "\n".join(report_lines)

    if output_path:
        try:
            with open(output_path, 'w') as f:
                f.write(report)
            return f"Report saved to {output_path}"
        except Exception as e:
            return f"Error saving report: {e}"

    return report


def main():
    """Main entry point for the integration gap validator."""
    parser = argparse.ArgumentParser(
        description="Integration Gap Validator for Agent Toolchains",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    parser.add_argument(
        'command',
        choices=['analyze', 'validate'],
        help="Command to execute"
    )

    parser.add_argument(
        '--toolchain',
        type=str,
        required=True,
        help="Path to the toolchain JSON file"
    )

    parser.add_argument(
        '--output',
        type=str,
        help="Output file path for the report"
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help="Enable verbose output (print JSON results)"
    )

    parser.add_argument(
        '--threshold-success',
        type=float,
        default=90.0,
        help="Success rate threshold (percentage)"
    )

    parser.add_argument(
        '--threshold-response',
        type=float,
        default=500.0,
        help="Response time threshold (ms)"
    )

    parser.add_argument(
        '--threshold-error',
        type=float,
        default=5.0,
        help="Error rate threshold (percentage)"
    )

    args = parser.parse_args()

    try:
        if args.command in ('analyze', 'validate'):
            # Load toolchain data
            toolchain_data = load_toolchain(args.toolchain)

            # Analyze
            results = analyze_toolchain(toolchain_data)

            # Output
            if args.verbose:
                print(json.dumps(results, indent=2))
                print()

            report = generate_report(results, args.output)
            print(report)

            # Note: Exit code 0 even if tools are unhealthy - the tool just reports
            # The exit code is reserved for execution errors (file not found, invalid JSON, etc.)

    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(2)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(3)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(4)


if __name__ == "__main__":
    main()
