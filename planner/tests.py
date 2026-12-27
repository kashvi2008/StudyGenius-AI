from django.test import RequestFactory, TestCase

from .models import StudySession, Subject
from .views import planner


class PlannerViewTests(TestCase):
    def test_planner_generates_timetable_for_nested_subject_fields(self):
        request = RequestFactory().post(
            "/planner/",
            {
                "subjects[0][name]": ["Mathematics"],
                "subjects[0][date]": ["2030-01-15"],
                "subjects[0][hours]": ["2"],
                "subjects[0][difficulty]": ["Hard"],
                "subjects[1][name]": ["Physics"],
                "subjects[1][date]": ["2030-01-20"],
                "subjects[1][hours]": ["3"],
                "subjects[1][difficulty]": ["Medium"],
            },
        )

        response = planner(request)

        self.assertEqual(response.status_code, 200)
        self.assertTrue(Subject.objects.filter(name="Mathematics").exists())
        self.assertTrue(StudySession.objects.filter(subject__name="Mathematics").exists())
