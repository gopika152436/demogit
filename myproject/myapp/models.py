from django.db import models
from django.contrib.auth.hashers import make_password


# =========================
# Admin Model
# =========================
class Admin(models.Model):
    admin_id = models.AutoField(primary_key=True)
    email = models.EmailField(unique=True)

    # Increased size for hashed passwords
    password = models.CharField(max_length=255)

    def save(self, *args, **kwargs):

        # Hash password before saving
        if not self.password.startswith('pbkdf2_'):
            self.password = make_password(self.password)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.email


# =========================
# Department Model
# =========================
class Department(models.Model):
    dept_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# =========================
# Employee Model
# =========================
class Employee(models.Model):
    emp_id = models.AutoField(primary_key=True)

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=50)

    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)

    hire_date = models.DateField()

    dept = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='employees'
    )

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


# =========================
# Project Model
# =========================
class Project(models.Model):

    project_id = models.AutoField(primary_key=True)

    project_name = models.CharField(max_length=100)

    start_date = models.DateField()
    end_date = models.DateField()

    dept = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='projects'
    )

    def __str__(self):
        return self.project_name


# =========================
# Employee Project Mapping
# =========================
class EmployeeProject(models.Model):

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name="employee_projects"
    )

    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="project_employees"
    )

    assigned_date = models.DateField()

    role = models.CharField(max_length=50)

    # Status fields
    approval_date = models.DateField(null=True, blank=True)

    work_done = models.TextField(blank=True)

    date_finish = models.DateField(null=True, blank=True)

    remark = models.TextField(blank=True)

    class Meta:
        unique_together = ('employee', 'project')

    def __str__(self):
        return f"{self.employee} - {self.project}"



# =========================
# Employee Salary
# =========================
class EmployeeSalary(models.Model):

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name='salaries'
    )

    salary = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return f"{self.employee} - {self.salary}"


# =========================
# Attendance
# =========================
class Attendance(models.Model):

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )

    first_date = models.DateTimeField()

    end_date = models.DateTimeField()

    status = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.employee} - {self.status}"


# =========================
# Leave Request
# =========================
class LeaveRequest(models.Model):

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name='leave_requests'
    )

    leave_type = models.CharField(max_length=100)

    start_date = models.DateField()

    end_date = models.DateField()

    status = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.employee} - {self.leave_type}"