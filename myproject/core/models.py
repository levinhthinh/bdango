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
  department= models.ForeignKey("Department", on_delete=models.CASCADE, related_name="project")
  project_manager= models.ForeignKey("user.User", blank=True, null=True, default=None, related_name="manage_projects") #change name
  start_time= models.DateTimeField(auto_now=False, auto_now_add=True)
  expect_finished_time= models.DateTimeField(auto_now=False, auto_now_add=False)
  end_time= models.DateTimeField(auto_now=False, auto_now_add=False, blank= True)
  is_finished= models.BooleanField(default=False)


class Task(models.Model):
  class Permission(models.TextChoices):
    EDITOR= "ED", "Editor"
    VIEWER= "VW", "Viewer"
  class Type(models.Choices):
    MEETING= "MEETING", "Meeting"
    NORMAL_TASK = "NORMAL_TASK", "Normal task"
    PERSONAL= "PERSONAL", "Personal task" #dung exclude de loc data
    # DAILY_TASK= "MEETING", "Meeting"
    # TEAM_BUILDING= "MEETING", "Meeting"

  name= models.CharField(max_length=50)
  type= models.CharField(choices= Type.choices, max_length=50, default= Type.NORMAL_TASK)
  description= models.CharField(max_length=100)
  project= models.ForeignKey("Project", on_delete=models.CASCADE, related_name="task", blank= True, null= True)
  assigned= models.ManyToManyField("user.User", related_name="task", blank=True, null= True)
  created_at= models.DateTimeField(auto_now=False, auto_now_add=True)
  finished_time= models.DateTimeField(auto_now=False, auto_now_add=False, blank=True, null= True)
  expected_start_time= models.DateTimeField(auto_now=False, auto_now_add=True)
  expected_end_time= models.DateTimeField(auto_now=False, auto_now_add=True)
  is_finished= models.BooleanField(default=False)

  #include validate data in serialize or forms.py for type of work


class Tag(models.Model):
  class Type(models.TextChoices):
    URGENT= "URGENT", "Urgent"
    SOON= "SOON", "Coming Soon"
    WORKING= "WORKING", "Working"
    OVERDUE= "OVERDUE", "Overdue"

  type= models.CharField(max_length=50 ,choices=Type.choices, blank=True, null= True)
  task= models.ManyToManyField(Task, related_name='tag')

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
