from django.db import models
from datetime import timedelta
# Create your models here.

class Department(models.Model):
  name= models.CharField(max_length=75)
  description= models.TextField()
  # project=models.ManyToManyField("Project")

class Project(models.Model):
  name= models.CharField(max_length=100)
  description= models.CharField(max_length=200)
  department= models.ForeignKey("Department", on_delete=models.CASCADE)
  start_time= models.DateTimeField(auto_now=False, auto_now_add=True)
  expect_finished_time= models.DateTimeField(auto_now=False, auto_now_add=False)
  end_time= models.DateTimeField(auto_now=False, auto_now_add=False)
  is_finished= models.BooleanField(default=False)


class Task(models.Model):
  name= models.CharField(max_length=50)
  description= models.CharField(max_length=100)
  project= models.ForeignKey("Project", on_delete=models.CASCADE)
  assigned= models.ManyToManyField("user.User")
  start_time= models.DateTimeField(auto_now=False, auto_now_add=True)
  end_time= models.DateTimeField( auto_now=False, auto_now_add=False)
  is_finished= models.BooleanField(default=False)

