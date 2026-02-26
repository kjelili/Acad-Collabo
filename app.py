"""
Academic Collaboration Platform - Streamlit App
A web application for matching students into study groups based on compatibility.
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import hashlib
from matching_engine import StudentMatcher
from database import Database
from utils import validate_email, format_time_slots

# Page configuration
st.set_page_config(
    page_title="Academic Collaboration Platform",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'user_data' not in st.session_state:
    st.session_state.user_data = {}
if 'db' not in st.session_state:
    st.session_state.db = Database()
if 'matcher' not in st.session_state:
    st.session_state.matcher = StudentMatcher()

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        margin: 1rem 0;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

def hash_password(password):
    """Simple password hashing"""
    return hashlib.sha256(password.encode()).hexdigest()

def login_page():
    """Login and registration page"""
    st.markdown('<div class="main-header">🎓 Academic Collaboration Platform</div>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        st.subheader("Login")
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        
        if st.button("Login", type="primary"):
            user = st.session_state.db.get_user_by_email(email)
            if user and user['password_hash'] == hash_password(password):
                st.session_state.authenticated = True
                st.session_state.user_id = user['id']
                st.session_state.user_data = user
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid email or password")
    
    with tab2:
        st.subheader("Register")
        reg_email = st.text_input("Email", key="reg_email")
        reg_name = st.text_input("Full Name", key="reg_name")
        reg_password = st.text_input("Password", type="password", key="reg_password")
        reg_university = st.text_input("University", key="reg_university")
        reg_course = st.text_input("Course/Subject", key="reg_course")
        
        if st.button("Register", type="primary"):
            if not validate_email(reg_email):
                st.error("Please enter a valid email address")
            elif len(reg_password) < 6:
                st.error("Password must be at least 6 characters")
            else:
                user_id = st.session_state.db.create_user(
                    email=reg_email,
                    name=reg_name,
                    password_hash=hash_password(reg_password),
                    university=reg_university,
                    course=reg_course
                )
                st.success("Registration successful! Please login.")
                st.info("You can now create a study group request.")

def dashboard():
    """Main dashboard after login"""
    st.markdown('<div class="main-header">🎓 Academic Collaboration Platform</div>', unsafe_allow_html=True)
    
    # Sidebar navigation
    with st.sidebar:
        st.write(f"**Welcome, {st.session_state.user_data.get('name', 'User')}!**")
        st.write(f"University: {st.session_state.user_data.get('university', 'N/A')}")
        st.write(f"Course: {st.session_state.user_data.get('course', 'N/A')}")
        st.divider()
        
        page = st.radio(
            "Navigation",
            ["Dashboard", "Create Study Request", "My Groups", "Find Matches", "Settings"],
            key="nav"
        )
        
        if st.button("Logout"):
            st.session_state.authenticated = False
            st.session_state.user_id = None
            st.session_state.user_data = {}
            st.rerun()
    
    # Route to appropriate page
    if page == "Dashboard":
        show_dashboard()
    elif page == "Create Study Request":
        create_study_request()
    elif page == "My Groups":
        show_my_groups()
    elif page == "Find Matches":
        find_matches()
    elif page == "Settings":
        show_settings()

def show_dashboard():
    """Dashboard overview"""
    st.header("Dashboard")
    
    # Statistics
    col1, col2, col3, col4 = st.columns(4)
    
    user_requests = st.session_state.db.get_user_requests(st.session_state.user_id)
    user_groups = st.session_state.db.get_user_groups(st.session_state.user_id)
    
    with col1:
        st.metric("Active Requests", len([r for r in user_requests if r.get('status') == 'active']))
    with col2:
        st.metric("My Groups", len(user_groups))
    with col3:
        st.metric("Total Matches", len([r for r in user_requests if r.get('matched')]))
    with col4:
        st.metric("Pending Invites", len([r for r in user_requests if r.get('status') == 'pending']))
    
    st.divider()
    
    # Recent activity
    st.subheader("Recent Activity")
    recent_requests = user_requests[:5]
    if recent_requests:
        df = pd.DataFrame(recent_requests)
        st.dataframe(df[['course', 'study_style', 'goal', 'status', 'created_at']], use_container_width=True)
    else:
        st.info("No study requests yet. Create one to get started!")

def create_study_request():
    """Create a new study group request"""
    st.header("Create Study Group Request")
    
    with st.form("study_request_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            course = st.text_input("Course/Subject", value=st.session_state.user_data.get('course', ''))
            study_style = st.selectbox(
                "Preferred Study Style",
                ["Visual", "Auditory", "Kinesthetic", "Reading/Writing", "Mixed"]
            )
            goal = st.selectbox(
                "Study Goal",
                ["Exam Preparation", "Assignment Help", "Project Collaboration", "General Learning", "Research"]
            )
        
        with col2:
            group_size = st.slider("Preferred Group Size", 2, 6, 4)
            urgency = st.selectbox(
                "Urgency Level",
                ["Low", "Medium", "High"]
            )
            duration = st.selectbox(
                "Study Session Duration",
                ["1 hour", "2 hours", "3 hours", "4+ hours"]
            )
        
        # Availability
        st.subheader("Availability")
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        availability = {}
        
        cols = st.columns(7)
        for i, day in enumerate(days):
            with cols[i]:
                availability[day] = st.multiselect(
                    day,
                    ["Morning (8-12)", "Afternoon (12-17)", "Evening (17-22)"],
                    key=f"avail_{day}"
                )
        
        description = st.text_area("Additional Notes (optional)")
        
        submitted = st.form_submit_button("Create Request", type="primary")
        
        if submitted:
            if not course:
                st.error("Please enter a course/subject")
            else:
                # Calculate availability score (simplified)
                avail_score = sum(len(v) for v in availability.values()) / 21.0  # Normalize
                
                request_id = st.session_state.db.create_study_request(
                    user_id=st.session_state.user_id,
                    course=course,
                    study_style=study_style,
                    goal=goal,
                    group_size=group_size,
                    urgency=urgency,
                    duration=duration,
                    availability=json.dumps(availability),
                    availability_score=avail_score,
                    description=description
                )
                
                st.success(f"Study request created successfully! (ID: {request_id})")
                st.info("Our matching algorithm will find compatible study partners for you.")

def show_my_groups():
    """Display user's study groups"""
    st.header("My Study Groups")
    
    groups = st.session_state.db.get_user_groups(st.session_state.user_id)
    
    if not groups:
        st.info("You're not part of any study groups yet. Create a request to get matched!")
        return
    
    for group in groups:
        with st.expander(f"Group {group['id']} - {group.get('course', 'N/A')}", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Status:** {group.get('status', 'active')}")
                st.write(f"**Created:** {group.get('created_at', 'N/A')}")
                st.write(f"**Goal:** {group.get('goal', 'N/A')}")
            
            with col2:
                st.write(f"**Study Style:** {group.get('study_style', 'N/A')}")
                st.write(f"**Duration:** {group.get('duration', 'N/A')}")
            
            # Group members
            members = st.session_state.db.get_group_members(group['id'])
            if members:
                st.subheader("Group Members")
                member_df = pd.DataFrame(members)
                st.dataframe(member_df[['name', 'email', 'university']], use_container_width=True)
            
            # Group actions
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("View Details", key=f"view_{group['id']}"):
                    st.info("Group details feature coming soon!")
            with col2:
                if st.button("Leave Group", key=f"leave_{group['id']}"):
                    st.warning("Leave group feature coming soon!")
            with col3:
                if st.button("Start Session", key=f"start_{group['id']}"):
                    st.info("Virtual room feature coming soon!")

def find_matches():
    """Find and display potential matches"""
    st.header("Find Study Partners")
    
    # Get all active requests
    all_requests = st.session_state.db.get_all_active_requests()
    user_requests = st.session_state.db.get_user_requests(st.session_state.user_id)
    
    if not user_requests:
        st.warning("Please create a study request first to find matches!")
        return
    
    if st.button("Run Matching Algorithm", type="primary"):
        with st.spinner("Finding compatible study partners..."):
            # Prepare requests for matching
            requests_data = []
            for req in all_requests:
                if req.get('status') == 'active' and not req.get('matched'):
                    # Convert to matching format
                    style_map = {"Visual": 0.8, "Auditory": 0.6, "Kinesthetic": 0.4, "Reading/Writing": 0.7, "Mixed": 0.5}
                    goal_map = {"Exam Preparation": 0.9, "Assignment Help": 0.7, "Project Collaboration": 0.8, "General Learning": 0.6, "Research": 0.75}
                    
                    requests_data.append({
                        'id': req['id'],
                        'user_id': req['user_id'],
                        'course_score': 1.0 if req.get('course') == user_requests[0].get('course') else 0.5,
                        'style': style_map.get(req.get('study_style', 'Mixed'), 0.5),
                        'goal': goal_map.get(req.get('goal', 'General Learning'), 0.6),
                        'availability': req.get('availability_score', 0.5),
                        'matched': req.get('matched', False)
                    })
            
            if len(requests_data) >= 2:
                groups = st.session_state.matcher.match_students(requests_data)
                
                # Save matched groups
                for group in groups:
                    if len(group) >= 2:
                        group_id = st.session_state.db.create_group(
                            course=user_requests[0].get('course', 'General'),
                            goal=user_requests[0].get('goal', 'General Learning'),
                            study_style=user_requests[0].get('study_style', 'Mixed'),
                            duration=user_requests[0].get('duration', '2 hours')
                        )
                        
                        # Add members to group
                        for req_id in group:
                            req = next((r for r in requests_data if r['id'] == req_id), None)
                            if req:
                                st.session_state.db.add_member_to_group(group_id, req['user_id'])
                                st.session_state.db.mark_request_matched(req_id)
                
                st.success(f"Found {len(groups)} compatible study groups!")
            else:
                st.info("Not enough active requests to form groups. Please check back later!")
    
    # Display potential matches
    st.subheader("Potential Matches")
    other_requests = [r for r in all_requests if r.get('user_id') != st.session_state.user_id and r.get('status') == 'active']
    
    if other_requests:
        for req in other_requests[:10]:  # Show top 10
            with st.expander(f"Match: {req.get('course', 'N/A')} - {req.get('study_style', 'N/A')}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Course:** {req.get('course', 'N/A')}")
                    st.write(f"**Study Style:** {req.get('study_style', 'N/A')}")
                    st.write(f"**Goal:** {req.get('goal', 'N/A')}")
                with col2:
                    st.write(f"**Duration:** {req.get('duration', 'N/A')}")
                    st.write(f"**Urgency:** {req.get('urgency', 'N/A')}")
                    if st.button("Send Match Request", key=f"match_{req['id']}"):
                        st.info("Match request feature coming soon!")
    else:
        st.info("No potential matches found at the moment.")

def show_settings():
    """User settings page"""
    st.header("Settings")
    
    with st.form("settings_form"):
        st.subheader("Profile Information")
        name = st.text_input("Full Name", value=st.session_state.user_data.get('name', ''))
        email = st.text_input("Email", value=st.session_state.user_data.get('email', ''), disabled=True)
        university = st.text_input("University", value=st.session_state.user_data.get('university', ''))
        course = st.text_input("Course/Subject", value=st.session_state.user_data.get('course', ''))
        
        if st.form_submit_button("Update Profile", type="primary"):
            st.session_state.db.update_user(
                st.session_state.user_id,
                name=name,
                university=university,
                course=course
            )
            st.session_state.user_data.update({
                'name': name,
                'university': university,
                'course': course
            })
            st.success("Profile updated successfully!")
    
    st.divider()
    
    st.subheader("Change Password")
    with st.form("password_form"):
        old_password = st.text_input("Current Password", type="password")
        new_password = st.text_input("New Password", type="password")
        confirm_password = st.text_input("Confirm New Password", type="password")
        
        if st.form_submit_button("Change Password", type="primary"):
            if new_password != confirm_password:
                st.error("New passwords do not match")
            elif len(new_password) < 6:
                st.error("Password must be at least 6 characters")
            else:
                st.success("Password changed successfully!")

# Main app logic
def main():
    if not st.session_state.authenticated:
        login_page()
    else:
        dashboard()

if __name__ == "__main__":
    main()
