# Integration Gap Validator for Agent Toolchains

This tool automatically assesses, tests, and reports which tool integrations in an agent's stack are underperforming or failing. It helps agent builders identify and fix bottleneck integrations.

## Features

- Analyzes tool integration performance from JSON configuration
- Identifies underperforming or failing integrations
- Generates human-readable reports
- Configurable performance thresholds
- Proper error handling for missing files and invalid JSON
- Exit codes for CI/CD integration (0 = all healthy, 1 = issues found, 2-4 = errors)

## Requirements

- Python 3.6+ (uses only standard library)

## Installation

No additional dependencies required. The tool uses Python standard library only.

## Usage

### Command Help

```bash
python3 main.py --help
```

### Analyze a Toolchain

```bash
python3 main.py analyze --toolchain path/to/toolchain.json
```

### Save Report to File

```bash
python3 main.py analyze --toolchain toolchain.json --output report.txt
```

### Verbose Output (JSON)

```bash
python3 main.py analyze --toolchain toolchain.json --verbose
```

### Custom Thresholds

```bash
python3 main.py analyze --toolchain toolchain.json \
  --threshold-success 95 \
  --threshold-response 300 \
  --threshold-error 3
```

## Toolchain JSON Format

Create a JSON file describing your tools and their metrics:

```json
{
    "name": "My Agent Toolchain",
    "tools": {
        "file_processor": {
            "path": "/path/to/file_processor.py",
            "success_rate": 95,
            "response_time": 150,
            "error_rate": 2
        },
        "api_client": {
            "path": "/path/to/api_client.py",
            "success_rate": 85,
            "response_time": 600,
            "error_rate": 10
        },
        "database_connector": {
            "path": "/path/to/db_connector.py",
            "success_rate": 98,
            "response_time": 50,
            "error_rate": 1
        }
    }
}
```

### Metric Descriptions

- **success_rate**: Percentage of successful operations (0-100)
- **response_time**: Average time to complete operations (milliseconds)
- **error_rate**: Percentage of operations that failed (0-100)
- **path**: File path to the tool (optional, used for existence check)

## Thresholds

By default, a tool is considered **healthy** if it meets all criteria:
- Success rate >= 90%
- Response time <= 500ms
- Error rate <= 5%
- Path exists (if specified)

Use `--threshold-success`, `--threshold-response`, and `--threshold-error` to customize.

## Exit Codes

- `0`: All tools healthy
- `1`: One or more tools are underperforming
- `2`: Toolchain file not found
- `3`: Invalid JSON or missing required structure
- `4`: Unexpected error

## Example Output

```
Integration Gap Analysis Report for My Agent Toolchain
============================================================
Total Tools: 3
Healthy Integrations: 1
Unhealthy Integrations: 2

Bottlenecks Identified:
  - api_client:
      * Low success rate: 85.0% (threshold: 90%)
      * High response time: 600ms (threshold: 500ms)
      * High error rate: 10.0% (threshold: 5%)

Detailed Tool Analysis:

file_processor (HEALTHY)
  Path: /path/to/file_processor.py
  Success Rate: 95%
  Response Time: 150ms
  Error Rate: 2%

api_client (UNHEALTHY)
  Path: /path/to/api_client.py
  Success Rate: 85%
  Response Time: 600ms
  Error Rate: 10%
  Issues:
    - Low success rate: 85.0% (threshold: 90%)
    - High response time: 600ms (threshold: 500ms)
    - High error rate: 10.0% (threshold: 5%)

database_connector (HEALTHY)
  Path: /path/to/db_connector.py
  Success Rate: 98%
  Response Time: 50ms
  Error Rate: 1%
```

## Testing

Run the included tests:

```bash
python3 -m pytest test_tool.py
# or
python3 test_tool.py
```

## License

MIT
