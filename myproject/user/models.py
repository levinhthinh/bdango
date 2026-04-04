from django.contrib.auth.models import AbstractUser
from django.db import models
from core.models import Department, Project, Task, DepartmentUser, ProjectUser, TaskUser


#TODO: is_owner, is_department_head()-> change roles
class User(AbstractUser):
  # already has username
  # cân nhắc thêm user_timezone. Sử dụng django utils timezone để convert on display 
  avatar= models.ImageField(upload_to='media/avatars', default="media/avatars/avatar-default.png")
  bio= models.TextField(blank=True, default="")
  department= models.ManyToManyField(Department, through=DepartmentUser, related_name="user")
  project= models.ManyToManyField(Project, through=ProjectUser, blank=True, related_name="user")
  task= models.ManyToManyField(Task, through=TaskUser, blank=True, related_name="user")


  first_name   = None
  last_name    = None

  def get_all_roles(self):
    #Su dung property cho intermediate table => filter de hon
    department_roles= DepartmentUser.objects.filter(user=self)
    project_role= ProjectUser.objects.filter(user=self)
    task_role= TaskUser.objects.filter(user=self)
    roles_list=[]

    if not department_roles.exists():
      return "This user doesnt have an assigned department"
    else:
      for role in department_roles:
        roles_list.append(f'{role.user_role} of {role.department.name}' )
    return ' ,'.join(roles_list)

  def __str__(self):
    return f"{self.username}: {self.get_all_roles()}"