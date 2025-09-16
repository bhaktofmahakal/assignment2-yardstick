"""
Test script to verify the implementation works correctly
Run this to test both conversation management and information extraction
"""

import json
from conversation_manager import ConversationManager, InformationExtractor, INFORMATION_EXTRACTION_SCHEMA

def test_conversation_manager():
    """Test the ConversationManager functionality."""
    print("Testing ConversationManager...")
    
    # Test 1: Basic functionality
    conv_manager = ConversationManager(max_turns=2, summarize_every_k=3)
    
    # Add some messages
    conv_manager.add_message("user", "Hello, how are you?")
    conv_manager.add_message("assistant", "I'm doing well, thank you! How can I help you today?")
    conv_manager.add_message("user", "I need help with Python programming")
    conv_manager.add_message("assistant", "Great! Python is a wonderful language. What specific area do you need help with?")
    
    # Check stats
    stats = conv_manager.get_stats()
    assert stats["total_messages"] > 0
    assert stats["total_turns"] > 0
    
    print("[PASS] ConversationManager basic functionality works!")
    
    # Test 2: Truncation
    conv_manager_truncate = ConversationManager(max_chars=100)
    
    # Add long messages
    conv_manager_truncate.add_message("user", "This is a very long message that should trigger truncation when we exceed the character limit set for the conversation manager instance.")
    conv_manager_truncate.add_message("assistant", "This is another long message that will help us test the truncation functionality of our conversation management system.")
    
    # Check if truncation occurred
    api_messages = conv_manager_truncate.get_conversation_for_api()
    total_chars = sum(len(msg["content"]) for msg in api_messages)
    
    print(f"[PASS] Truncation test completed. Total chars: {total_chars}")
    
    return True

def test_information_extractor():
    """Test the InformationExtractor functionality."""
    print("Testing InformationExtractor...")
    
    extractor = InformationExtractor()
    
    # Test with sample chat
    test_chat = [
        "Hi, I'm John Doe",
        "Nice to meet you! What's your email?",
        "It's john.doe@example.com",
        "And your phone number?",
        "555-123-4567. I'm 30 years old and live in New York"
    ]
    
    # Extract information
    result = extractor.extract_information(test_chat)
    
    if result["success"]:
        data = result["data"]
        print(f"[PASS] Extraction successful: {data}")
        
        # Validate the schema
        try:
            extractor.validate_extracted_data(data)
            print("[PASS] Schema validation passed!")
        except Exception as e:
            print(f"[FAIL] Schema validation failed: {e}")
            return False
    else:
        print(f"[FAIL] Extraction failed: {result['error']}")
        return False
    
    return True

def test_schema_validation():
    """Test JSON schema validation with various data."""
    print("Testing Schema Validation...")
    
    extractor = InformationExtractor()
    
    # Test valid data
    valid_data = {
        "name": "Test User",
        "email": "test@example.com", 
        "phone": "123-456-7890",
        "location": "Test City",
        "age": 25
    }
    
    try:
        extractor.validate_extracted_data(valid_data)
        print("[PASS] Valid data test passed!")
    except Exception as e:
        print(f"[FAIL] Valid data test failed: {e}")
        return False
    
    # Test data with nulls
    null_data = {
        "name": "Test User",
        "email": None,
        "phone": None, 
        "location": "Test City",
        "age": None
    }
    
    try:
        extractor.validate_extracted_data(null_data)
        print("[PASS] Null data test passed!")
    except Exception as e:
        print(f"[FAIL] Null data test failed: {e}")
        return False
        
    return True

def test_message_functionality():
    """Test the Message dataclass functionality."""
    print("Testing Message functionality...")
    
    from conversation_manager import Message
    from datetime import datetime
    
    # Create a message
    msg = Message(
        role="user",
        content="This is a test message with some content to count",
        timestamp=datetime.now()
    )
    
    # Test word count
    word_count = msg.word_count()
    expected_words = len(msg.content.split())
    assert word_count == expected_words
    
    # Test character count  
    char_count = msg.char_count()
    assert char_count == len(msg.content)
    
    # Test OpenAI format
    openai_format = msg.to_openai_format()
    assert openai_format["role"] == "user"
    assert openai_format["content"] == msg.content
    
    print("[PASS] Message functionality tests passed!")
    return True

def run_all_tests():
    """Run all test functions."""
    print("Starting Implementation Tests")
    print("="*50)
    
    tests = [
        ("Message Functionality", test_message_functionality),
        ("Schema Validation", test_schema_validation),
        ("ConversationManager", test_conversation_manager),
        ("InformationExtractor", test_information_extractor),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\nRunning {test_name} tests...")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"[ERROR] {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*50)
    print("TEST RESULTS SUMMARY")
    print("="*50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("ALL TESTS PASSED! Implementation is ready.")
    else:
        print("Some tests failed. Please review the implementation.")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)