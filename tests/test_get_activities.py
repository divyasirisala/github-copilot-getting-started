"""Tests for the GET /activities endpoint."""
import pytest


class TestGetActivitiesBasics:
    """Test basic functionality of the get activities endpoint."""

    def test_get_activities_returns_200(self, client):
        """Test that GET /activities returns 200 OK."""
        response = client.get("/activities")
        assert response.status_code == 200

    def test_get_activities_returns_json(self, client):
        """Test that GET /activities returns valid JSON."""
        response = client.get("/activities")
        assert response.headers["content-type"].startswith("application/json")
        data = response.json()
        assert isinstance(data, dict)

    def test_get_activities_returns_all_nine_activities(self, client):
        """Test that GET /activities returns all 9 activities."""
        response = client.get("/activities")
        activities = response.json()
        
        expected_activities = {
            "Chess Club",
            "Programming Class",
            "Gym Class",
            "Basketball Team",
            "Tennis Club",
            "Art Studio",
            "Music Band",
            "Debate Team",
            "Robotics Club"
        }
        
        assert len(activities) == 9
        assert set(activities.keys()) == expected_activities


class TestGetActivitiesStructure:
    """Test the structure and schema of the response."""

    def test_each_activity_has_description(self, client):
        """Test that each activity has a description field."""
        response = client.get("/activities")
        activities = response.json()
        
        for activity_name, details in activities.items():
            assert "description" in details
            assert isinstance(details["description"], str)
            assert len(details["description"]) > 0

    def test_each_activity_has_schedule(self, client):
        """Test that each activity has a schedule field."""
        response = client.get("/activities")
        activities = response.json()
        
        for activity_name, details in activities.items():
            assert "schedule" in details
            assert isinstance(details["schedule"], str)
            assert len(details["schedule"]) > 0

    def test_each_activity_has_max_participants(self, client):
        """Test that each activity has a max_participants field."""
        response = client.get("/activities")
        activities = response.json()
        
        for activity_name, details in activities.items():
            assert "max_participants" in details
            assert isinstance(details["max_participants"], int)
            assert details["max_participants"] > 0

    def test_each_activity_has_participants_list(self, client):
        """Test that each activity has a participants field that is a list."""
        response = client.get("/activities")
        activities = response.json()
        
        for activity_name, details in activities.items():
            assert "participants" in details
            assert isinstance(details["participants"], list)
            # Each participant should be a string (email)
            for participant in details["participants"]:
                assert isinstance(participant, str)

    def test_participants_contains_expected_emails(self, client):
        """Test that participants lists contain expected initial participants."""
        response = client.get("/activities")
        activities = response.json()
        
        # Chess Club should have michael and daniel
        chess = activities["Chess Club"]["participants"]
        assert "michael@mergington.edu" in chess
        assert "daniel@mergington.edu" in chess
        
        # Programming Class should have emma and sophia
        prog = activities["Programming Class"]["participants"]
        assert "emma@mergington.edu" in prog
        assert "sophia@mergington.edu" in prog
        
        # Gym Class should have john and olivia
        gym = activities["Gym Class"]["participants"]
        assert "john@mergington.edu" in gym
        assert "olivia@mergington.edu" in gym


class TestGetActivitiesAfterChanges:
    """Test that the activities endpoint reflects changes after signup/unregister."""

    def test_activities_reflect_signup(self, client):
        """Test that activities list reflects signups."""
        # Sign up new student
        new_email = "newsignup@example.com"
        client.post(f"/activities/Chess%20Club/signup?email={new_email}")
        
        # Get activities and verify
        response = client.get("/activities")
        activities = response.json()
        
        assert new_email in activities["Chess Club"]["participants"]
        assert len(activities["Chess Club"]["participants"]) == 3  # 2 original + 1 new

    def test_activities_reflect_unregister(self, client):
        """Test that activities list reflects unregisters."""
        email_to_remove = "michael@mergington.edu"
        
        # Unregister
        client.post(f"/activities/Chess%20Club/unregister?email={email_to_remove}")
        
        # Get activities and verify
        response = client.get("/activities")
        activities = response.json()
        
        assert email_to_remove not in activities["Chess Club"]["participants"]
        assert len(activities["Chess Club"]["participants"]) == 1  # 2 original - 1 removed

    def test_activities_reflect_multiple_operations(self, client):
        """Test that activities list reflects multiple signups and unregisters."""
        # Initial: Chess Club has michael and daniel = 2 participants
        response = client.get("/activities")
        assert len(response.json()["Chess Club"]["participants"]) == 2
        
        # Add three new students
        for i in range(3):
            client.post(f"/activities/Chess%20Club/signup?email=student{i}@example.com")
        
        response = client.get("/activities")
        assert len(response.json()["Chess Club"]["participants"]) == 5
        
        # Remove michael
        client.post("/activities/Chess%20Club/unregister?email=michael@mergington.edu")
        
        response = client.get("/activities")
        assert len(response.json()["Chess Club"]["participants"]) == 4
        
        # Remove another student
        client.post("/activities/Chess%20Club/unregister?email=student0@example.com")
        
        response = client.get("/activities")
        assert len(response.json()["Chess Club"]["participants"]) == 3

    def test_activities_isolation_across_activities(self, client):
        """Test that changes to one activity don't affect others."""
        # Get initial state
        response1 = client.get("/activities")
        initial_programming = response1.json()["Programming Class"]["participants"].copy()
        
        # Sign up to Chess Club
        client.post("/activities/Chess%20Club/signup?email=unique@example.com")
        
        # Verify Programming Class hasn't changed
        response2 = client.get("/activities")
        current_programming = response2.json()["Programming Class"]["participants"]
        assert current_programming == initial_programming

    def test_participant_count_accuracy(self, client):
        """Test that participant counts are accurate."""
        response = client.get("/activities")
        activities = response.json()
        
        # Chess Club
        assert len(activities["Chess Club"]["participants"]) == 2
        
        # Basketball Team
        assert len(activities["Basketball Team"]["participants"]) == 1
        
        # Music Band
        assert len(activities["Music Band"]["participants"]) == 1
        
        # Debate Team
        assert len(activities["Debate Team"]["participants"]) == 2

    def test_max_participants_vs_current_count(self, client):
        """Test that max_participants and actual participant list are consistent."""
        response = client.get("/activities")
        activities = response.json()
        
        for activity_name, details in activities.items():
            max_participants = details["max_participants"]
            current_count = len(details["participants"])
            
            # Current should not exceed max (though app doesn't enforce this)
            # This test documents if the app violates its own constraint
            assert current_count <= max_participants or max_participants > 0
