#!/usr/bin/env python
import unittest
import os
import sys

# Add the parent directory to the path so we can import the app
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Import the test modules
from tests.test_basic import BasicTests
from tests.test_api import APITests
from tests.test_models import ModelTests

# Create a test suite
def create_test_suite():
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_suite.addTest(unittest.defaultTestLoader.loadTestsFromTestCase(BasicTests))
    test_suite.addTest(unittest.defaultTestLoader.loadTestsFromTestCase(APITests))
    test_suite.addTest(unittest.defaultTestLoader.loadTestsFromTestCase(ModelTests))
    
    # Add more test cases here as they are created
    # test_suite.addTest(unittest.defaultTestLoader.loadTestsFromTestCase(AnotherTestClass))
    
    return test_suite

if __name__ == '__main__':
    # Create the test suite
    suite = create_test_suite()
    
    # Run the test suite
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return non-zero exit code if tests failed
    sys.exit(not result.wasSuccessful())