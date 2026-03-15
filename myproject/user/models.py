from django.contrib.auth.models import AbstractUser
from django.db import models
from core.models import Department, Project, Task, DepartmentUser, ProjectUser, TaskUser

class User(AbstractUser):
  # already has username
  avatar= models.ImageField(upload_to=None, height_field=None, width_field=None, max_length=None)
  bio= models.TextField(blank=True, default="")
  department= models.ManyToManyField(Department, through=DepartmentUser, related_name="users")
  project= models.ManyToManyField(Project, through=ProjectUser, blank=True, related_name="users")
  task= models.ManyToManyField(Task, through=TaskUser, blank=True, related_name="users")


  first_name   = None
  last_name    = None

  def get_department_role(self):
    roles= DepartmentUser.objects.filter(user=self)
    if not roles.exists():
      return "This user doesnt have an assigned department"
    else:
      for role in roles:
        str_out+= f"{role.user_role} of {role.department.name}"

    return str_out
    #dung append ",".join(list) => format || get_user_role_display()

  def __str__(self):
    return f"{self.username}: {self.get_department_role()}"