from django.contrib.auth.models import AbstractUser
from django.db import models
#TODO: unique constraint từ intermediate table sang user 
#TODO: setup related names cho các class
##########################################################################
# Intermediate tables để kiểm soát roles dễ dàng hơn
##########################################################################
class DepartmentUser(models.Model):
  class Roles(models.TextChoices):
    HEAD= "HD", "Head"
    MEMBER= "MB", "Member"
  user= models.ForeignKey("user.User", on_delete=models.CASCADE)
  department= models.ForeignKey("Department", on_delete=models.CASCADE)
  roles= models.CharField(max_length=50, choices=Roles.choices, default= Roles.MEMBER)

  def __str__(self):
    return f"Department: {self.department} user: {self.user.username}"

  class Meta:
    unique_together= ('user','department')

class ProjectUser(models.Model):
  class Roles(models.TextChoices):
    PROJECT_LEADER= "PJ_LD", "Project Leader"
    PROJECT_MEMBER= "PJ_MB", "Project Member"
  
  user= models.ForeignKey("user.User", on_delete=models.CASCADE)
  project= models.ForeignKey("Department", on_delete=models.CASCADE)
  roles= models.CharField(max_length=50, choices=Roles.choices, default= Roles.PROJECT_MEMBER)

  def __str__(self):
    return f"Project: {self.project} user: {self.user.username}"

  class Meta:
    unique_together= ('user','project')

class TasktUser(models.Model):
  class Roles(models.TextChoices):
    EDITOR= "ED", "Editor"
    VIEWER= "VW", "Viewer"
  
  user= models.ForeignKey("user.User", on_delete=models.CASCADE)
  task= models.ForeignKey("task", on_delete=models.CASCADE)
  roles= models.CharField(max_length=50, choices=Roles.choices, default= Roles.VIEWER)

  def __str__(self):
    return f"Task: {self.task} user: {self.user.username}"

  class Meta:
    unique_together= ('user','task')

##########################################################################
# User
##########################################################################

class User(AbstractUser):
  department= models.ManyToManyField("core.Department", through=DepartmentUser)
  project= models.ManyToManyField(department.Project, through=ProjectUser, default= None, blank=True)
  task= models.ManyToManyField(project.Task, through=TasktUser, default=None, blank=True)

  first_name   = None
  last_name    = None
  class Meta:
    pass
  #unique contrainst