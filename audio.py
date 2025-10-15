from gtts import gTTS

text = """
Team Meeting - 15 Oct 2025

Attendees: Nikhil, Priya, Arjun, Sara

Agenda:
1. Review project milestones
2. Discuss upcoming deadlines
3. Allocate tasks for new features

Discussion:
- Nikhil reviewed the completed milestones. The team is on track.
- Priya mentioned that the UI design for the dashboard needs extra testing.
- Arjun suggested implementing the API caching to improve performance.
- Sara highlighted that the documentation should be updated alongside new features.

Decisions:
- Proceed with API caching implementation next week.
- Dashboard UI testing will be done by Priya and Sara.

Action Items:
1. Task: Implement API caching
   Assignee: Arjun
   Due Date: 22 Oct 2025
   Notes: Ensure all endpoints are optimized

2. Task: Test dashboard UI
   Assignee: Priya, Sara
   Due Date: 20 Oct 2025
   Notes: Focus on responsiveness and cross-browser compatibility

3. Task: Update documentation
   Assignee: Nikhil
   Due Date: 25 Oct 2025
   Notes: Include new API changes

"""

tts = gTTS(text=text, lang='en')
tts.save("sample_meeting.mp3")
print("Saved sample_meeting.mp3")
