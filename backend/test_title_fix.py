#!/usr/bin/env python3
from parser.structure_detector import rule_based_detect

def test_title_detection():
    print("🧪 Testing title detection fix...")

    # Test case 1: First paragraph, short text (should be title)
    para1 = {
        "index": 0,
        "text": "Test Manuscript Title",
        "style": "Normal",
        "bold": False,
        "font_size": 12
    }

    detected_type, confidence = rule_based_detect(para1)
    print(f"Para 1 (index 0, short): '{para1['text']}' -> {detected_type} (confidence: {confidence})")

    # Test case 2: Later paragraph, short text (should not be title)
    para2 = {
        "index": 5,
        "text": "Introduction",
        "style": "Normal",
        "bold": False,
        "font_size": 12
    }

    detected_type2, confidence2 = rule_based_detect(para2)
    print(f"Para 2 (index 5, short): '{para2['text']}' -> {detected_type2} (confidence: {confidence2})")

    # Test case 3: First paragraph, long text (should not be title)
    para3 = {
        "index": 0,
        "text": "This is a very long paragraph that exceeds 150 characters and should not be detected as a title even though it's the first paragraph in the document because it's too long to be a typical title.",
        "style": "Normal",
        "bold": False,
        "font_size": 12
    }

    detected_type3, confidence3 = rule_based_detect(para3)
    print(f"Para 3 (index 0, long): '{para3['text'][:50]}...' -> {detected_type3} (confidence: {confidence3})")

    print("✅ Title detection test completed!")

if __name__ == "__main__":
    test_title_detection()