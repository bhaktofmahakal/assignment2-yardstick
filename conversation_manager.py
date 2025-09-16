"""
Conversation Management & Classification using Groq API

This module implements two core tasks:
1. Managing Conversation History with Summarization
2. JSON Schema Classification & Information Extraction

Implementation for assignment requirements using Groq API with OpenAI SDK.
"""

import json
import time
import logging
import os
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass, asdict
from datetime import datetime
import jsonschema
from openai import OpenAI

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# API Configuration
try:
    from config import Config
    GROQ_API_KEY = Config.get_api_key()
    GROQ_BASE_URL = Config.GROQ_BASE_URL
except ImportError:
    # Fallback for standalone usage
    GROQ_API_KEY = os.getenv('GROQ_API_KEY', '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')
    GROQ_BASE_URL = "https://api.groq.com/openai/v1"

# Initialize OpenAI client for Groq
client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url=GROQ_BASE_URL
)


@dataclass
class Message:
    """Represents a single message in a conversation."""
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: datetime
    
    def __post_init__(self):
        if isinstance(self.timestamp, str):
            self.timestamp = datetime.fromisoformat(self.timestamp)
    
    def to_openai_format(self) -> Dict[str, str]:
        """Convert to OpenAI API format."""
        return {
            "role": self.role,
            "content": self.content
        }
    
    def word_count(self) -> int:
        """Return word count of the message content."""
        return len(self.content.split())
    
    def char_count(self) -> int:
        """Return character count of the message content."""
        return len(self.content)


class ConversationManager:
    """Manages conversation history with summarization features."""
    
    def __init__(
        self, 
        model: str = "llama-3.1-8b-instant",
        max_turns: Optional[int] = None,
        max_chars: Optional[int] = None,
        max_words: Optional[int] = None,
        summarize_every_k: int = 5
    ):
        self.client = client
        self.model = model
        self.messages: List[Message] = []
        self.summaries: List[str] = []
        
        # Truncation settings
        self.max_turns = max_turns
        self.max_chars = max_chars
        self.max_words = max_words
        
        # Summarization settings
        self.summarize_every_k = summarize_every_k
        self.turn_counter = 0
        
        logger.info(f"ConversationManager initialized with model: {model}")
    
    def add_message(self, role: str, content: str) -> None:
        """Add a message to the conversation."""
        message = Message(
            role=role,
            content=content,
            timestamp=datetime.now()
        )
        self.messages.append(message)
        
        if role == "user":
            self.turn_counter += 1
            
        logger.info(f"Added {role} message (Turn: {self.turn_counter})")
        
        # Check if summarization is needed
        if self.turn_counter % self.summarize_every_k == 0 and self.turn_counter > 0:
            self._periodic_summarization()
    
    def _should_truncate(self) -> bool:
        """Check if conversation should be truncated based on limits."""
        if self.max_turns and len(self.messages) > self.max_turns * 2:  # user + assistant = 2 messages per turn
            return True
            
        if self.max_chars:
            total_chars = sum(msg.char_count() for msg in self.messages)
            if total_chars > self.max_chars:
                return True
                
        if self.max_words:
            total_words = sum(msg.word_count() for msg in self.messages)
            if total_words > self.max_words:
                return True
                
        return False
    
    def _truncate_conversation(self) -> None:
        """Truncate conversation based on configured limits."""
        if not self._should_truncate():
            return
            
        logger.info("Truncating conversation due to limits")
        
        if self.max_turns:
            # Keep only last max_turns * 2 messages
            self.messages = self.messages[-(self.max_turns * 2):]
        
        elif self.max_chars or self.max_words:
            # Remove oldest messages until under limit
            while self._should_truncate() and len(self.messages) > 2:
                self.messages.pop(0)
    
    def _generate_summary(self, messages_to_summarize: List[Message]) -> str:
        """Generate a summary of given messages using Groq API."""
        if not messages_to_summarize:
            return ""
            
        # Prepare conversation text for summarization
        conversation_text = "\n".join([
            f"{msg.role.title()}: {msg.content}"
            for msg in messages_to_summarize
        ])
        
        summary_prompt = f"""Summarize this conversation in 2-3 sentences, focusing on the main topics and key points:

{conversation_text}

Summary:"""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": summary_prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            summary = response.choices[0].message.content.strip()
            logger.info(f"Generated summary: {summary[:100]}...")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return "Summary generation failed."
    
    def _periodic_summarization(self) -> None:
        """Perform periodic summarization after every k-th turn."""
        logger.info(f"Performing periodic summarization (Turn {self.turn_counter})")
        
        # Summarize all messages except the most recent ones
        messages_to_summarize = self.messages[:-4]  # Keep last 2 turns
        
        if messages_to_summarize:
            summary = self._generate_summary(messages_to_summarize)
            self.summaries.append(summary)
            
            # Replace old messages with summary
            summary_message = Message(
                role="system",
                content=f"Previous conversation summary: {summary}",
                timestamp=datetime.now()
            )
            
            # Keep system summary + recent messages
            self.messages = [summary_message] + self.messages[-4:]
    
    def get_conversation_for_api(self) -> List[Dict[str, str]]:
        """Get conversation in OpenAI API format, applying truncation if needed."""
        self._truncate_conversation()
        return [msg.to_openai_format() for msg in self.messages]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get conversation statistics."""
        total_messages = len(self.messages)
        total_chars = sum(msg.char_count() for msg in self.messages)
        total_words = sum(msg.word_count() for msg in self.messages)
        
        return {
            "total_messages": total_messages,
            "total_turns": self.turn_counter,
            "total_chars": total_chars,
            "total_words": total_words,
            "summaries_generated": len(self.summaries),
            "avg_message_length": total_chars / total_messages if total_messages > 0 else 0
        }
    
    def display_conversation(self) -> None:
        """Display the current conversation in a readable format."""
        print("\n" + "="*60)
        print("CURRENT CONVERSATION")
        print("="*60)
        
        for i, msg in enumerate(self.messages, 1):
            print(f"\n{i}. {msg.role.upper()}:")
            print(f"   {msg.content}")
            print(f"   [{msg.timestamp.strftime('%H:%M:%S')}]")
        
        if self.summaries:
            print("\n" + "-"*40)
            print("GENERATED SUMMARIES:")
            print("-"*40)
            for i, summary in enumerate(self.summaries, 1):
                print(f"\nSummary {i}: {summary}")
        
        # Display stats
        stats = self.get_stats()
        print("\n" + "-"*40)
        print("CONVERSATION STATS:")
        print("-"*40)
        for key, value in stats.items():
            print(f"{key.replace('_', ' ').title()}: {value}")
        print("="*60)


# Define JSON Schema for information extraction
INFORMATION_EXTRACTION_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {
            "type": ["string", "null"],
            "description": "Full name of the person"
        },
        "email": {
            "type": ["string", "null"],
            "pattern": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$",
            "description": "Email address"
        },
        "phone": {
            "type": ["string", "null"],
            "description": "Phone number in any format"
        },
        "location": {
            "type": ["string", "null"],
            "description": "Location, city, state, or country"
        },
        "age": {
            "type": ["integer", "null"],
            "minimum": 0,
            "maximum": 150,
            "description": "Age in years"
        }
    },
    "required": [],
    "additionalProperties": False
}

# Function definition for OpenAI function calling
EXTRACT_INFORMATION_FUNCTION = {
    "name": "extract_user_information",
    "description": "Extract personal information from user messages including name, email, phone, location, and age",
    "parameters": INFORMATION_EXTRACTION_SCHEMA
}


class InformationExtractor:
    """Extracts structured information from chat messages using function calling."""
    
    def __init__(self, model: str = "llama-3.1-8b-instant"):
        self.client = client
        self.model = model
        self.schema = INFORMATION_EXTRACTION_SCHEMA
        self.function_def = EXTRACT_INFORMATION_FUNCTION
        
        logger.info(f"InformationExtractor initialized with model: {model}")
    
    def extract_information(self, chat_messages: List[str]) -> Dict[str, Any]:
        """Extract information from a list of chat messages."""
        
        # Combine all messages into a single conversation context
        conversation_text = "\n".join([
            f"Message {i+1}: {msg}"
            for i, msg in enumerate(chat_messages)
        ])
        
        extraction_prompt = f"""Extract any personal information from this conversation (name, email, phone, location, age). Return null for missing information.

Conversation:
{conversation_text}

Extract the information using the provided function."""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": extraction_prompt}
                ],
                functions=[self.function_def],
                function_call={"name": "extract_user_information"},
                temperature=0.1
            )
            
            # Extract function call result
            function_call = response.choices[0].message.function_call
            if function_call and function_call.name == "extract_user_information":
                extracted_data = json.loads(function_call.arguments)
                
                # Validate against schema
                self.validate_extracted_data(extracted_data)
                
                logger.info(f"Successfully extracted information: {extracted_data}")
                return {
                    "success": True,
                    "data": extracted_data,
                    "error": None
                }
            else:
                logger.warning("No function call found in response")
                return {
                    "success": False,
                    "data": None,
                    "error": "No function call found"
                }
                
        except Exception as e:
            logger.error(f"Error extracting information: {e}")
            return {
                "success": False,
                "data": None,
                "error": str(e)
            }
    
    def validate_extracted_data(self, data: Dict[str, Any]) -> bool:
        """Validate extracted data against the JSON schema."""
        try:
            jsonschema.validate(data, self.schema)
            logger.info("Data validation successful")
            return True
        except jsonschema.ValidationError as e:
            logger.error(f"Data validation failed: {e}")
            raise e
    
    def display_extraction_result(self, result: Dict[str, Any], chat_messages: List[str]) -> None:
        """Display extraction results in a formatted way."""
        print("\n" + "="*60)
        print("INFORMATION EXTRACTION RESULT")
        print("="*60)
        
        print("\nINPUT CHAT MESSAGES:")
        print("-" * 30)
        for i, msg in enumerate(chat_messages, 1):
            print(f"{i}. {msg}")
        
        print("\nEXTRACTED INFORMATION:")
        print("-" * 30)
        
        if result["success"]:
            data = result["data"]
            for field, value in data.items():
                status = "[FOUND]" if value is not None else "[NOT FOUND]"
                print(f"{status} {field.title()}: {value if value is not None else 'Not available'}")
        else:
            print(f"[ERROR] Extraction failed: {result['error']}")
        
        print("="*60)


def demo_conversation_management():
    """Demonstrate conversation management functionality."""
    print("DEMO: Conversation Management")
    print("="*50)

    # Create conversation manager with turn-based limit
    conv_manager = ConversationManager(
        max_turns=3,  # Keep only last 3 turns
        summarize_every_k=4  # Summarize every 4 turns
    )

    # Simulate a conversation
    sample_conversations = [
        ("user", "Hello, I'm looking for help with my Python project"),
        ("assistant", "Hi! I'd be happy to help you with your Python project. What specific issues are you facing?"),
        ("user", "I'm having trouble with file handling and reading CSV files"),
        ("assistant", "CSV file handling is common in Python. You can use the built-in csv module or pandas library. What's your specific use case?"),
        ("user", "I need to process large CSV files with customer data for analysis"),
        ("assistant", "For large CSV files, I'd recommend using pandas with chunking. Here's an example: pd.read_csv('file.csv', chunksize=1000)"),
        ("user", "That's helpful! Can you also help me with data visualization?"),
        ("assistant", "Absolutely! For data visualization, matplotlib and seaborn are excellent choices. What type of charts do you need?"),
    ]

    # Add messages to conversation
    for role, content in sample_conversations:
        conv_manager.add_message(role, content)
        time.sleep(0.2)  # Small delay

    # Display the conversation
    conv_manager.display_conversation()


def demo_information_extraction():
    """Demonstrate information extraction functionality."""
    print("\nDEMO: Information Extraction")
    print("="*50)
    
    # Initialize the information extractor
    extractor = InformationExtractor()

    # Sample chats for extraction
    sample_chats = [
        # Chat 1: Customer service
        [
            "Hi, I'm having trouble with my order",
            "I can help you with that. Could you please provide your name and email?",
            "My name is Sarah Johnson and my email is sarah.j@email.com",
            "Thank you Sarah. What's your phone number for verification?",
            "It's +1-555-123-4567. I'm located in New York",
            "Perfect. I see you're 28 years old based on your account. Let me look into your order issue."
        ],
        # Chat 2: Job application
        [
            "I'd like to apply for the software developer position",
            "Great! Can you tell me a bit about yourself?",
            "I'm Mike Chen, a 32-year-old developer from San Francisco",
            "Excellent! What's the best way to reach you?",
            "You can email me at mike.chen.dev@gmail.com",
            "Do you have a phone number where we can reach you?",
            "Yes, it's 415-987-6543"
        ],
        # Chat 3: Casual conversation
        [
            "Hey there! How's it going?",
            "Hi! I'm good, thanks. Just moved to Austin, Texas recently",
            "That's awesome! Austin is a great city. What do you do there?",
            "I'm a freelance designer. By the way, I'm Emma",
            "Nice to meet you Emma! How are you liking Austin so far?",
            "I love it! The food scene is amazing. I'm 26 and this is my first time living in Texas"
        ]
    ]

    for i, chat in enumerate(sample_chats, 1):
        print(f"\nSAMPLE CHAT {i}:")
        result = extractor.extract_information(chat)
        extractor.display_extraction_result(result, chat)


if __name__ == "__main__":
    print("="*80)
    print("CONVERSATION MANAGEMENT & CLASSIFICATION DEMO")
    print("="*80)
    
    # Run demonstrations
    demo_conversation_management()
    demo_information_extraction()
    
    print("\n" + "="*80)
    print("DEMO COMPLETED SUCCESSFULLY!")
    print("="*80)