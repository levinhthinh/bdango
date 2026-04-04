from django.db import models
from datetime import timedelta, time
from django.utils import timezone
from django.db.models import GeneratedField, F, ExpressionWrapper
# can nhac them class Color sdung cho Deparment + task organization/ tags
# class Color(models.TextChoices):
#   RED= "#012hex code", "red"

class Department(models.Model):
  class Role(models.TextChoices):
    HEAD= "DP_HD", "Head"
    MEMBER= "DP_MB", "Member"
  name= models.CharField(max_length=75)
  description= models.TextField()
  created_at= models.DateTimeField(auto_now=False, auto_now_add=True)


class Project(models.Model):
  class Role(models.TextChoices):
    PROJECT_MANAGER= "PJ_MN", "Project Manager"
    PROJECT_LEADER= "PJ_LD", "Project Leader"
    PROJECT_MEMBER= "PJ_MB", "Project Member"

  name= models.CharField(max_length=100)
  description= models.CharField(max_length=200)
  department= models.ForeignKey("core.Department", on_delete=models.CASCADE, related_name="project")
  project_manager= models.ForeignKey("user.User", on_delete=models.CASCADE, blank=True, null=True, default=None, related_name="manage_project") #change name
  created_at= models.DateTimeField(auto_now=False, auto_now_add=True)
  
  start_time= models.DateTimeField(auto_now=False, auto_now_add=False, blank=True, null=True)
  expected_finish_time= models.DateTimeField(auto_now=False, auto_now_add=False)
  
  is_finished= models.BooleanField(default=False)
  finish_time= models.DateTimeField(auto_now=False, auto_now_add=False, blank= True)

    

class Task(models.Model):
  class Permission(models.TextChoices):
    EDITOR= "ED", "Editor"
    VIEWER= "VW", "Viewer"
  class Type(models.TextChoices):
    MEETING_TASK= "MEETING", "Meeting"
    NORMAL_TASK = "NORMAL", "Normal task"
    PERSONAL_TASK= "PERSONAL", "Personal task" #dung exclude de loc data
    AMOUNT_TASK= "AMOUNT", "Amount"
    DAILY_TASK= "DAILY", "Daily"

  name= models.CharField(max_length=50)
  type= models.CharField(choices= Type.choices, max_length=50, default= Type.NORMAL_TASK)
  description= models.CharField(max_length=100)
  project= models.ForeignKey("core.Project", on_delete=models.CASCADE, related_name="task", blank= True, null= True)
  created_at= models.DateTimeField(auto_now=False, auto_now_add=True)
  finished_time= models.DateTimeField(auto_now=False, auto_now_add=False, blank=True, null= True)
  is_finished= models.BooleanField(default=False) #easier filter 
  
  start_time= models.DateTimeField(auto_now=False, auto_now_add=True)
  total_time= models.DurationField()

  expected_end_time= GeneratedField(expression=ExpressionWrapper(F('start_time')+ F('total_time'), output_field= models.DateTimeField()),
                                           output_field=models.DateTimeField(),
                                           db_persist=True
                                           )
  

  #value có thể thay thế bằng importance 
  # important= models.SmallIntegerField() #validate 1-100 <=> % amount of work || self.important /sum(*important)= x% of task/ project done for anaylitics
  importance= models.PositiveSmallIntegerField(default=10)
  value= models.PositiveSmallIntegerField()#validation.
  
  #su dung expressionwrapper -> urgency 1-100
  #urgency scale: 
  # max/longest possible time(project.endtime)          today
  # 1                                                    100
  # nhan cheo, chia ngang
  #sua timezone.now
  urgency = GeneratedField(expression=ExpressionWrapper( - F('expected_end_time'), output_field= models.DateTimeField()),
                          output_field= models.DateTimeField(),
                          db_persist=True
                          )
  
  # ratings => tags + filter 
  # niceness= (value+ urgency)/2| generatedfield: expression-math, output_feild= float, db_persist= true. ~ copy multiply layer math

  #dung validate| add, remove, clear
  tag= models.ManyToManyField("core.Tag", related_name='tasks')

  #dung cho subtasks
  parent= models.ForeignKey("core.Task", on_delete=models.CASCADE, blank=True, default=None, null=True, related_name="children")
  #include validate data in serialize or forms.py for type of work

  #use annotations, project.id != project_id | project.id calls DB
  def get_tasks(self):
    current_project= Project.objects.get(id =self.project)
    if current_project:
      sum_importance= 0
      for task in current_project.task:
          sum_importance+= task.importance
    
    return sum_importance or f'not found current project or error {current_project} proj_id:{self.project}'



class Tag(models.Model):
  class Type(models.TextChoices):
    URGENT= "URGENT", "Urgent"
    SOON= "SOON", "Coming Soon"
    WORKING= "WORKING", "Working"
    OVERDUE= "OVERDUE", "Overdue"

  type= models.CharField(max_length=50 ,choices=Type.choices, blank=True, null= True)
  #color


class Comment(models.Model):
  content=models.CharField(max_length=300)
  created_at= models.DateTimeField(auto_now=False, auto_now_add=False)
  updated_at= models.DateTimeField(auto_now=False, auto_now_add=True)

  user= models.ForeignKey("user.User", on_delete=models.CASCADE, related_name="comments")
  task= models.ForeignKey("core.Task", on_delete=models.CASCADE, related_name="comments")
  #dung cho phan reply
  parent= models.ForeignKey("core.Comment", on_delete=models.CASCADE,blank=True , default=None, null=True, related_name="children")

  #xu li depth, sdung save
  # curent= self.parent
  # while current.exist
  # level+=1
  # current= curerent.parent
  # return level 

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

  #cân nhắc sử dụng property => get roles, dễ tổng hợp hơn cho User model
  def __str__(self):
    return f"Task: {self.task} user: {self.user.username}"

  class Meta:
    unique_together= ('user','task')
