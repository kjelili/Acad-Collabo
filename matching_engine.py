"""
Student Matching Engine
Uses machine learning to match students into compatible study groups.
"""

import numpy as np
from sklearn.neighbors import NearestNeighbors
from typing import List, Dict


class StudentMatcher:
    """Matching engine for grouping students based on compatibility"""
    
    def __init__(self):
        self.nn_model = None
    
    def match_students(self, requests: List[Dict]) -> List[List[int]]:
        """
        Match students into study groups based on compatibility.
        
        Args:
            requests: List of student request dictionaries with features:
                - id: request ID
                - course_score: similarity score for course (0-1)
                - style: learning style match (0-1)
                - goal: study goal match (0-1)
                - availability: availability overlap (0-1)
                - matched: boolean indicating if already matched
        
        Returns:
            List of groups, where each group is a list of request IDs
        """
        if len(requests) < 2:
            return []
        
        # Filter out already matched requests
        unmatched = [r for r in requests if not r.get('matched', False)]
        
        if len(unmatched) < 2:
            return []
        
        # Extract feature vectors
        vectors = []
        request_ids = []
        
        for req in unmatched:
            # Feature vector: [course_score, style, goal, availability]
            vectors.append([
                req.get('course_score', 0.5),
                req.get('style', 0.5),
                req.get('goal', 0.5),
                req.get('availability', 0.5)
            ])
            request_ids.append(req['id'])
        
        X = np.array(vectors)
        
        # Use NearestNeighbors to find compatible students
        # We want groups of 2-4 students
        n_neighbors = min(4, len(unmatched))
        nn = NearestNeighbors(n_neighbors=n_neighbors, metric='cosine')
        nn.fit(X)
        
        groups = []
        matched_indices = set()
        
        # Form groups
        for i in range(len(unmatched)):
            if i in matched_indices:
                continue
            
            # Find nearest neighbors
            distances, indices = nn.kneighbors([X[i]])
            
            # Form a group with this student and their nearest neighbors
            group = [request_ids[i]]
            matched_indices.add(i)
            
            # Add compatible neighbors (excluding self)
            for idx in indices[0][1:]:  # Skip first (self)
                if idx not in matched_indices and idx < len(unmatched):
                    group.append(request_ids[idx])
                    matched_indices.add(idx)
                    
                    # Limit group size to 4
                    if len(group) >= 4:
                        break
            
            # Only add groups with at least 2 members
            if len(group) >= 2:
                groups.append(group)
        
        return groups
    
    def calculate_compatibility_score(self, student1: Dict, student2: Dict) -> float:
        """
        Calculate compatibility score between two students.
        
        Returns:
            Compatibility score between 0 and 1
        """
        # Weighted average of different factors
        course_match = 1.0 if student1.get('course') == student2.get('course') else 0.3
        style_match = 0.8 if student1.get('style') == student2.get('style') else 0.5
        goal_match = 0.9 if student1.get('goal') == student2.get('goal') else 0.6
        
        # Calculate availability overlap (simplified)
        avail1 = student1.get('availability_score', 0.5)
        avail2 = student2.get('availability_score', 0.5)
        availability_match = 1.0 - abs(avail1 - avail2)
        
        # Weighted combination
        score = (
            0.4 * course_match +
            0.2 * style_match +
            0.2 * goal_match +
            0.2 * availability_match
        )
        
        return score
