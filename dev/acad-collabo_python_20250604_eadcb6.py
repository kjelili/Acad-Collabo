# matching_engine.py
from sklearn.neighbors import NearestNeighbors
import numpy as np

def match_students(requests):
    vectors = []
    for r in requests:
        # Feature: course_sim, style_match, goal_match, availability_overlap
        vectors.append([r['course_score'], r['style'], r['goal'], r['availability']])
    
    X = np.array(vectors)
    nn = NearestNeighbors(n_neighbors=4, metric='cosine')
    nn.fit(X)
    
    groups = []
    for i in range(len(requests)):
        if not requests[i]['matched']:
            _, indices = nn.kneighbors([X[i]])
            group = [requests[idx]['id'] for idx in indices[0] 
                    if not requests[idx]['matched']][:4]
            for uid in group:
                requests[uid]['matched'] = True
            groups.append(group)
    return groups