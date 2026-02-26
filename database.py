"""
Database Module
Handles data persistence using SQLite (can be easily switched to PostgreSQL).
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional
import os


class Database:
    """Database handler for the application"""
    
    def __init__(self, db_path: str = "acad_collab.db"):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                university TEXT,
                course TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Study requests table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS study_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                course TEXT NOT NULL,
                study_style TEXT,
                goal TEXT,
                group_size INTEGER DEFAULT 4,
                urgency TEXT,
                duration TEXT,
                availability TEXT,
                availability_score REAL DEFAULT 0.5,
                description TEXT,
                status TEXT DEFAULT 'active',
                matched BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        
        # Groups table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course TEXT,
                goal TEXT,
                study_style TEXT,
                duration TEXT,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Group members table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS group_members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                group_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (group_id) REFERENCES groups(id),
                FOREIGN KEY (user_id) REFERENCES users(id),
                UNIQUE(group_id, user_id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    # User operations
    def create_user(self, email: str, name: str, password_hash: str, 
                   university: str = "", course: str = "") -> int:
        """Create a new user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO users (email, name, password_hash, university, course)
                VALUES (?, ?, ?, ?, ?)
            """, (email, name, password_hash, university, course))
            conn.commit()
            user_id = cursor.lastrowid
            return user_id
        except sqlite3.IntegrityError:
            raise ValueError("Email already exists")
        finally:
            conn.close()
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return dict(row)
        return None
    
    def update_user(self, user_id: int, **kwargs):
        """Update user information"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        allowed_fields = ['name', 'university', 'course']
        updates = []
        values = []
        
        for field, value in kwargs.items():
            if field in allowed_fields:
                updates.append(f"{field} = ?")
                values.append(value)
        
        if updates:
            values.append(user_id)
            cursor.execute(f"""
                UPDATE users SET {', '.join(updates)}
                WHERE id = ?
            """, values)
            conn.commit()
        
        conn.close()
    
    # Study request operations
    def create_study_request(self, user_id: int, course: str, study_style: str = "",
                           goal: str = "", group_size: int = 4, urgency: str = "",
                           duration: str = "", availability: str = "",
                           availability_score: float = 0.5, description: str = "") -> int:
        """Create a new study request"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO study_requests 
            (user_id, course, study_style, goal, group_size, urgency, duration, 
             availability, availability_score, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, course, study_style, goal, group_size, urgency, duration,
              availability, availability_score, description))
        
        conn.commit()
        request_id = cursor.lastrowid
        conn.close()
        
        return request_id
    
    def get_user_requests(self, user_id: int) -> List[Dict]:
        """Get all requests for a user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM study_requests 
            WHERE user_id = ? 
            ORDER BY created_at DESC
        """, (user_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_all_active_requests(self) -> List[Dict]:
        """Get all active study requests"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT sr.*, u.name, u.email, u.university
            FROM study_requests sr
            JOIN users u ON sr.user_id = u.id
            WHERE sr.status = 'active'
            ORDER BY sr.created_at DESC
        """)
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def mark_request_matched(self, request_id: int):
        """Mark a request as matched"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE study_requests 
            SET matched = 1, status = 'matched'
            WHERE id = ?
        """, (request_id,))
        
        conn.commit()
        conn.close()
    
    # Group operations
    def create_group(self, course: str = "", goal: str = "", 
                    study_style: str = "", duration: str = "") -> int:
        """Create a new study group"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO groups (course, goal, study_style, duration)
            VALUES (?, ?, ?, ?)
        """, (course, goal, study_style, duration))
        
        conn.commit()
        group_id = cursor.lastrowid
        conn.close()
        
        return group_id
    
    def add_member_to_group(self, group_id: int, user_id: int):
        """Add a member to a group"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO group_members (group_id, user_id)
                VALUES (?, ?)
            """, (group_id, user_id))
            conn.commit()
        except sqlite3.IntegrityError:
            # Member already in group
            pass
        finally:
            conn.close()
    
    def get_user_groups(self, user_id: int) -> List[Dict]:
        """Get all groups for a user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT g.* FROM groups g
            JOIN group_members gm ON g.id = gm.group_id
            WHERE gm.user_id = ?
            ORDER BY g.created_at DESC
        """, (user_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_group_members(self, group_id: int) -> List[Dict]:
        """Get all members of a group"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT u.id, u.name, u.email, u.university
            FROM users u
            JOIN group_members gm ON u.id = gm.user_id
            WHERE gm.group_id = ?
        """, (group_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
