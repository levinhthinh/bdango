from django.db import models
from datetime import timedelta
# Create your models here.

class Department(models.Model):
  class Role(models.TextChoices):
    HEAD= "DP_HD", "Head"
    MEMBER= "DP_MB", "Member"
  name= models.CharField(max_length=75)
  description= models.TextField()

class Project(models.Model):
  class Role(models.TextChoices):
    PROJECT_MANAGER= "PJ_MN", "Project Manager"
    PROJECT_LEADER= "PJ_LD", "Project Leader"
    PROJECT_MEMBER= "PJ_MB", "Project Member"

  name= models.CharField(max_length=100)
  description= models.CharField(max_length=200)
  department= models.ForeignKey("Department", on_delete=models.CASCADE, related_name="projects")
  project_manager= models.ForeignKey("user.User", blank=True, default=None, related_name="manage_projects")
  start_time= models.DateTimeField(auto_now=False, auto_now_add=True)
  expect_finished_time= models.DateTimeField(auto_now=False, auto_now_add=False)
  end_time= models.DateTimeField(auto_now=False, auto_now_add=False)
  is_finished= models.BooleanField(default=False)


class Task(models.Model):
  class Permission(models.TextChoices):
    EDITOR= "ED", "Editor"
    VIEWER= "VW", "Viewer"
  
  name= models.CharField(max_length=50)
  description= models.CharField(max_length=100)
  project= models.ForeignKey("Project", on_delete=models.CASCADE, related_name="tasks")
  assigned= models.ManyToManyField("user.User", related_name="tasks")
  created_at= models.DateTimeField(auto_now=False, auto_now_add=True)
  finished_time= models.DateTimeField(auto_now=False, auto_now_add=False)
  expected_start_time= models.DateTimeField(auto_now=False, auto_now_add=True)
  expected_end_time= models.DateTimeField(auto_now=False, auto_now_add=True)
  is_finished= models.BooleanField(default=False) #redundance

class Tag(models.Model):
  class Type(models.TextChoices):
    URGENT= "URGENT", "Urgent"
    SOON= "SOON", "Coming Soon"
    WORKING= "WORKING", "Working"
    OVERDUE= "OVERDUE", "Overdue"

  type= models.CharField(max_length=50 ,choices=Type.choices)
  task= models.ManyToManyField(Task)

##########################################################################
# Intermediate tables để kiểm soát roles dễ dàng hơn
# Check nếu User đủ điều kiện để tạo table
# <=> def Save: nếu project A, Department A. ok 
# <=> def Save: nếu project B, Department A. no ok 
##########################################################################

class DepartmentUser(models.Model):
  user= models.ForeignKey("user.User", on_delete=models.CASCADE)
  department= models.ForeignKey(Department, on_delete=models.CASCADE)
  user_role= models.CharField(max_length=50, choices=Department.Role.choices, default= Department.Role.MEMBER)
  join_date =models.DateField(auto_now=False, auto_now_add=False)

  def __str__(self):
    return f"Department: {self.department} user: {self.user.username}"

  class Meta:
    unique_together= ('user','department')

class ProjectUser(models.Model):
  user= models.ForeignKey("user.User", on_delete=models.CASCADE)
  project= models.ForeignKey(Project, on_delete=models.CASCADE)
  user_role= models.CharField(max_length=50, choices=Project.Role.choices, default= Project.Role.PROJECT_MEMBER)

  def __str__(self):
    return f"Project: {self.project} user: {self.user.username}"

  class Meta:
    unique_together= ('user','project')

class TaskUser(models.Model):
  user= models.ForeignKey("user.User", on_delete=models.CASCADE)
  task= models.ForeignKey(Task, on_delete=models.CASCADE)
  user_role= models.CharField(max_length=50, choices=Task.Permission.choices, default= Task.Permission.VIEWER)

  def __str__(self):
    return f"Task: {self.task} user: {self.user.username}"

  class Meta:
    unique_together= ('user','task')
