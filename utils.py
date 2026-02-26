"""
Utility functions for the application
"""

import re
from typing import Dict, List


def validate_email(email: str) -> bool:
    """Validate email address format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def format_time_slots(availability: Dict) -> str:
    """Format availability dictionary into readable string"""
    if not availability:
        return "Not specified"
    
    formatted = []
    for day, slots in availability.items():
        if slots:
            formatted.append(f"{day}: {', '.join(slots)}")
    
    return "; ".join(formatted) if formatted else "Not specified"


def calculate_availability_overlap(avail1: Dict, avail2: Dict) -> float:
    """Calculate overlap score between two availability dictionaries"""
    if not avail1 or not avail2:
        return 0.0
    
    total_slots = 0
    matching_slots = 0
    
    for day in avail1.keys():
        slots1 = set(avail1.get(day, []))
        slots2 = set(avail2.get(day, []))
        
        if slots1 or slots2:
            total_slots += max(len(slots1), len(slots2))
            matching_slots += len(slots1 & slots2)
    
    if total_slots == 0:
        return 0.0
    
    return matching_slots / total_slots


def sanitize_input(text: str, max_length: int = 500) -> str:
    """Sanitize user input"""
    if not text:
        return ""
    
    # Remove potentially dangerous characters
    text = text.strip()
    text = text[:max_length]
    
    return text
