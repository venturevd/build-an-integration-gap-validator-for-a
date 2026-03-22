#!/usr/bin/env python3
"""
Test script for Integration Gap Validator

This script tests the integration gap validator functionality.
"""

import json
import os
import subprocess
import tempfile
import unittest


class TestIntegrationGapValidator(unittest.TestCase):
    """Test cases for the integration gap validator."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_toolchain = {
            'tools': {
                'tool1': {
                    'success_rate': 98.0,
                    'response_time': 150.0,
                    'error_rate': 1.0
                },
                'tool2': {
                    'success_rate': 85.0,
                    'response_time': 600.0,
                    'error_rate': 10.0
                }
            }
        }

    def test_validator_analyzes_toolchain(self):
        """Test that the validator correctly analyzes a toolchain."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            json.dump(self.test_toolchain, f)
            toolchain_path = f.name

        try:
            result = subprocess.run(
                ['python3', 'main.py', 'analyze', '--toolchain', toolchain_path],
                capture_output=True,
                text=True
            )

            self.assertEqual(result.returncode, 0)
            self.assertIn('Integration Gap Analysis Report', result.stdout)
            self.assertIn('tool1', result.stdout)
            self.assertIn('tool2', result.stdout)
            self.assertIn('Status: healthy', result.stdout)
            self.assertIn('Status: underperforming', result.stdout)
        finally:
            os.unlink(toolchain_path)


if __name__ == "__main__":
    unittest.main()