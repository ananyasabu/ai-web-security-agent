# test_detectors.py
from plugins.sql_injection.detector import SQLInjectionDetector
from plugins.xss.detector import XSSDetector
from utils.feature_extractor import explain_features

def test_detection():
    sql_detector = SQLInjectionDetector()
    xss_detector = XSSDetector()
    
    # Test cases
    test_requests = [
        {
            "name": "SQL Injection",
            "request": {
                "url": "http://test.com/page.php?id=1",
                "params": {"id": "' OR 1=1--"},
                "method": "GET"
            }
        },
        {
            "name": "XSS Attack",
            "request": {
                "url": "http://test.com/search.php",
                "params": {"q": "<script>alert('xss')</script>"},
                "method": "GET"
            }
        },
        {
            "name": "Normal Request",
            "request": {
                "url": "http://test.com/page.php?id=1",
                "params": {"id": "123"},
                "method": "GET"
            }
        }
    ]
    
    for test in test_requests:
        print(f"\n{'='*50}")
        print(f"Testing: {test['name']}")
        print(f"{'='*50}")
        
        # Show features
        explain_features(test['request'])
        
        # Test SQL detection
        sql_result = sql_detector.detect(test['request'])
        print(f"\nSQL Detector: {sql_result}")
        
        # Test XSS detection
        xss_result = xss_detector.detect(test['request'])
        print(f"XSS Detector: {xss_result}")

if __name__ == "__main__":
    test_detection()
