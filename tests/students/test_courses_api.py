import pytest
from django.urls import reverse
from model_bakery import baker
from rest_framework import status
from rest_framework.test import APIClient

from students.models import Course, Student

pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def course_factory():
    def _create_course(**kwargs):
        return baker.make(Course, **kwargs)

    return _create_course


@pytest.fixture
def student_factory():
    def _create_student(**kwargs):
        return baker.make(Student, **kwargs)

    return _create_student


def test_retrieve_course(api_client, course_factory):
    course = course_factory()
    url = reverse("courses-detail", args=[course.id])

    response = api_client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert response.data["id"] == course.id
    assert response.data["name"] == course.name


def test_list_courses(api_client, course_factory):
    courses = course_factory(_quantity=3)
    url = reverse("courses-list")

    response = api_client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 3
    assert {item["id"] for item in response.data} == {course.id for course in courses}


def test_filter_courses_by_id(api_client, course_factory):
    target_course = course_factory()
    course_factory()
    course_factory()

    url = reverse("courses-list")
    response = api_client.get(url, {"id": target_course.id})

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["id"] == target_course.id


def test_filter_courses_by_name(api_client, course_factory):
    target_course = course_factory(name="Python")
    course_factory(name="Java")
    course_factory(name="Go")

    url = reverse("courses-list")
    response = api_client.get(url, {"name": "Python"})

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["id"] == target_course.id
    assert response.data[0]["name"] == "Python"


def test_create_course(api_client):
    payload = {
        "name": "New course",
        "students": [],
    }
    url = reverse("courses-list")

    response = api_client.post(url, payload, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    assert Course.objects.filter(
        id=response.data["id"],
        name="New course",
    ).exists()


def test_update_course(api_client, course_factory):
    course = course_factory(name="Old name")
    payload = {
        "name": "Updated name",
        "students": [],
    }
    url = reverse("courses-detail", args=[course.id])

    response = api_client.put(url, payload, format="json")

    assert response.status_code == status.HTTP_200_OK
    course.refresh_from_db()
    assert course.name == "Updated name"


def test_delete_course(api_client, course_factory):
    course = course_factory()
    url = reverse("courses-detail", args=[course.id])

    response = api_client.delete(url)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Course.objects.filter(id=course.id).exists()
