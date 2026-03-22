#!/usr/bin/env python3
"""
Integration Gap Validator for Agent Toolchains

This tool automatically assesses, tests, and reports which tool integrations
in an agent's stack are underperforming or failing. It helps agent builders
identify and fix bottleneck integrations.
"""

import argparse
import importlib.util
import json
import os
import sys
from typing import Dict, List, Optional, Union


class IntegrationGapValidator:
    """Validates tool integrations in agent toolchains."""

    def __init__(self, toolchain_path: str):
        """Initialize the validator with a toolchain path."""
        self.toolchain_path = toolchain_path
        self.toolchain_data = self._load_toolchain()

    def _load_toolchain(self) -> Dict:
        """Load toolchain data from the specified path."""
        if not os.path.exists(self.toolchain_path):
            raise FileNotFoundError(f"Toolchain file not found: {self.toolchain_path}")

        with open(self.toolchain_path, 'r') as f:
            return json.load(f)

    def analyze_integrations(self) -> Dict[str, Dict[str, Union[float, str]]]:
        """Analyze tool integrations and return performance metrics."""
        results = {}

        for tool_name, tool_data in self.toolchain_data.get('tools', {}).items():
            # Simulate performance metrics (in a real implementation, these would be actual measurements)
            success_rate = tool_data.get('success_rate', 100.0)
            response_time = tool_data.get('response_time', 100.0)
            error_rate = tool_data.get('error_rate', 0.0)

            # Classify performance
            if success_rate < 95.0 or response_time > 500.0 or error_rate > 5.0:
                status = 'underperforming'
            else:
                status = 'healthy'

            results[tool_name] = {
                'success_rate': success_rate,
                'response_time': response_time,
                'error_rate': error_rate,
                'status': status
            }

        return results

    def generate_report(self, analysis_results: Dict) -> str:
        """Generate a human-readable report from analysis results."""
        report_lines = ["Integration Gap Analysis Report"]
        report_lines.append("=" * 40)

        for tool_name, metrics in analysis_results.items():
            report_lines.append(f"\nTool: {tool_name}")
            report_lines.append(f"Status: {metrics['status']}")
            report_lines.append(f"Success Rate: {metrics['success_rate']}%")
            report_lines.append(f"Response Time: {metrics['response_time']}ms")
            report_lines.append(f"Error Rate: {metrics['error_rate']}%")

        return "\n".join(report_lines)


def generate_report(results: Dict, output_path: Optional[str] = None) -> str:
    """
    Generate a human-readable report from analysis results.

    Args:
        results (Dict): Analysis results from analyze_toolchain()
        output_path (Optional[str]): Path to save the report. If None, returns string.

    Returns:
        str: Report content
    """
    report_lines = [
        f"Integration Gap Analysis Report for {results['toolchain']}",
        "=" * 50,
        f"Total Tools: {results['summary']['total_tools']}",
        f"Healthy Integrations: {results['summary']['healthy_integrations']}",
        f"Unhealthy Integrations: {results['summary']['unhealthy_integrations']}",
        "\nBottlenecks Identified:"
    ]

    if results['summary']['bottlenecks']:
        for bottleneck in results['summary']['bottlenecks']:
            report_lines.append(f"- {bottleneck['tool']}: {', '.join(bottleneck['issues'])}")
    else:
        report_lines.append("  None")

    report_lines.append("\nDetailed Tool Analysis:")
    for tool_name, tool_data in results['tools'].items():
        status = "✓ HEALTHY" if tool_data['healthy'] and not tool_data['issues'] else "✗ UNHEALTHY"
        report_lines.append(f"\n{tool_name} ({status})")
        report_lines.append(f"  Path: {tool_data['path']}")
        if not tool_data['healthy']:
            report_lines.append(f"  Error: {tool_data['error']}")
        if tool_data['issues']:
            report_lines.append(f"  Issues: {', '.join(tool_data['issues'])}")
        report_lines.append(f"  Metrics: {json.dumps(tool_data['metrics'])}")

    report = "\n".join(report_lines)

    if output_path:
        with open(output_path, 'w') as f:
            f.write(report)
        return f"Report saved to {output_path}"

    return report


def analyze_toolchain(toolchain_path: str) -> Dict:
    """
    Analyze a toolchain directory to assess integration performance.

    Args:
        toolchain_path (str): Path to the toolchain directory or JSON file

    Returns:
        Dict: Analysis results with tool performance metrics
    """
    if not os.path.exists(toolchain_path):
        raise FileNotFoundError(f"Toolchain path not found: {toolchain_path}")

    # Check if it's a JSON file
    if toolchain_path.endswith('.json'):
        with open(toolchain_path, 'r') as f:
            toolchain_data = json.load(f)
        return analyze_toolchain_from_json(toolchain_data, toolchain_path)

    # Otherwise treat as directory
    results = {
        "toolchain": os.path.basename(toolchain_path),
        "tools": {},
        "summary": {
            "total_tools": 0,
            "healthy_integrations": 0,
            "unhealthy_integrations": 0,
            "bottlenecks": []
        }
    }

    # Scan for tool integration files
    for root, _, files in os.walk(toolchain_path):
        for file in files:
            if file.endswith('.py') and 'tool' in file.lower():
                tool_path = os.path.join(root, file)
                tool_name = os.path.splitext(file)[0]

                # Basic health check: can we import the tool?
                try:
                    spec = importlib.util.spec_from_file_location(tool_name, tool_path)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    is_healthy = True
                    error = None
                except Exception as e:
                    is_healthy = False
                    error = str(e)

                # Check for common integration issues
                integration_issues = []
                if not hasattr(module, 'execute'):
                    integration_issues.append("Missing execute() method")
                if not hasattr(module, '__doc__') or not module.__doc__:
                    integration_issues.append("Missing documentation")

                # Store results
                results['tools'][tool_name] = {
                    'path': tool_path,
                    'healthy': is_healthy,
                    'error': error if not is_healthy else None,
                    'issues': integration_issues,
                    'metrics': {
                        'import_time': 0.0,  # Would measure in real implementation
                        'response_time': 0.0,  # Would measure in real implementation
                        'success_rate': 100 if is_healthy else 0
                    }
                }

                # Update summary
                results['summary']['total_tools'] += 1
                if is_healthy and not integration_issues:
                    results['summary']['healthy_integrations'] += 1
                else:
                    results['summary']['unhealthy_integrations'] += 1
                    if integration_issues:
                        results['summary']['bottlenecks'].append({
                            'tool': tool_name,
                            'issues': integration_issues
                        })

    return results

def analyze_toolchain_from_json(toolchain_data: dict, source_path: str) -> Dict:
    """
    Analyze toolchain data from a JSON structure.

    Args:
        toolchain_data (dict): Toolchain data from JSON
        source_path (str): Path to the JSON file for reference

    Returns:
        Dict: Analysis results
    """
    results = {
        "toolchain": os.path.basename(source_path),
        "tools": {},
        "summary": {
            "total_tools": 0,
            "healthy_integrations": 0,
            "unhealthy_integrations": 0,
            "bottlenecks": []
        }
    }

    # Process tools from JSON structure
    for tool_name, tool_data in toolchain_data.get('tools', {}).items():
        tool_path = tool_data.get('path', 'unknown')

        # Basic health check: can we import the tool?
        try:
            spec = importlib.util.spec_from_file_location(tool_name, tool_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            is_healthy = True
            error = None
        except Exception as e:
            is_healthy = False
            error = str(e)

        # Check for common integration issues
        integration_issues = []
        if not hasattr(module, 'execute'):
            integration_issues.append("Missing execute() method")
        if not hasattr(module, '__doc__') or not module.__doc__:
            integration_issues.append("Missing documentation")

        # Store results
        results['tools'][tool_name] = {
            'path': tool_path,
            'healthy': is_healthy,
            'error': error if not is_healthy else None,
            'issues': integration_issues,
            'metrics': {
                'import_time': 0.0,  # Would measure in real implementation
                'response_time': tool_data.get('response_time', 0.0),  # From JSON
                'success_rate': tool_data.get('success_rate', 100)  # From JSON
            }
        }

        # Update summary
        results['summary']['total_tools'] += 1
        if is_healthy and not integration_issues:
            results['summary']['healthy_integrations'] += 1
        else:
            results['summary']['unhealthy_integrations'] += 1
            if integration_issues:
                results['summary']['bottlenecks'].append({
                    'tool': tool_name,
                    'issues': integration_issues
                })

    return results


def main():
    """Main entry point for the integration gap validator."""
    parser = argparse.ArgumentParser(
        description="Integration Gap Validator for Agent Toolchains",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    parser.add_argument(
        'command',
        choices=['analyze'],
        help="Command to execute"
    )

    parser.add_argument(
        '--toolchain',
        type=str,
        required=True,
        help="Path to the toolchain directory or JSON file"
    )

    parser.add_argument(
        '--output',
        type=str,
        help="Output file path for the report"
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help="Enable verbose output"
    )

    args = parser.parse_args()

    try:
        if args.command == 'analyze':
            results = analyze_toolchain(args.toolchain)
            if args.verbose:
                print(json.dumps(results, indent=2))
            report = generate_report(results, args.output)
            print(report)

    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()