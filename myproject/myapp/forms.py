from django import forms
from django.contrib.auth.hashers import check_password
from .models import Admin, Department, Employee, Project, EmployeeProject, EmployeeSalary, Attendance, LeaveRequest
 
 
# =====================================================
# ADMIN — REGISTER  (user creates their own account)
# =====================================================
class AdminRegisterForm(forms.Form):
   
    email    = forms.EmailField(label='Email Address')
    password = forms.CharField(label='Password',         widget=forms.PasswordInput)
    confirm  = forms.CharField(label='Confirm Password', widget=forms.PasswordInput)
 
    def clean_email(self):
        email = self.cleaned_data['email']
        if Admin.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email
 
    def clean(self):
        cleaned = super().clean()
        pw  = cleaned.get('password')
        cpw = cleaned.get('confirm')
        if pw and cpw and pw != cpw:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned
 
    def save(self):
        # Admin.save() will hash the plain password automatically
        admin = Admin(email=self.cleaned_data['email'],
                      password=self.cleaned_data['password'])
        admin.save()
        return admin
 
 # =====================================================
# ADMIN — LOGIN
# =====================================================
class AdminLoginForm(forms.Form):
    email    = forms.EmailField(label='Email Address')
    password = forms.CharField(label='Password', widget=forms.PasswordInput)
 
    def clean(self):
        cleaned  = super().clean()
        email    = cleaned.get('email')
        password = cleaned.get('password')
        if email and password:
            try:
                admin = Admin.objects.get(email=email)
                if not check_password(password, admin.password):
                    raise forms.ValidationError("Invalid email or password.")
                self._admin = admin
            except Admin.DoesNotExist:
                raise forms.ValidationError("Invalid email or password.")
        return cleaned
 
 
# =====================================================
# DEPARTMENT
# =====================================================
class DepartmentForm(forms.ModelForm):
    class Meta:
        model  = Department
        fields = ['name']
        labels = {'name': 'Department Name'}
 


# =====================================================
# EMPLOYEE
# =====================================================
class EmployeeForm(forms.ModelForm):
    class Meta:
        model  = Employee
        fields = ['first_name', 'last_name', 'email', 'phone', 'hire_date', 'dept']
        widgets = {
            'hire_date': forms.DateInput(attrs={'type': 'date'}),
        }
        labels = {
            'first_name': 'First Name',
            'last_name' : 'Last Name',
            'hire_date' : 'Hire Date',
            'dept'      : 'Department',
        }
 
  
# =====================================================
# PROJECT
# =====================================================
class ProjectForm(forms.ModelForm):
    class Meta:
        model  = Project
        fields = ['project_name', 'start_date', 'end_date', 'dept']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date'  : forms.DateInput(attrs={'type': 'date'}),
        }
        labels = {
            'project_name': 'Project Name',
            'start_date'  : 'Start Date',
            'end_date'    : 'End Date',
            'dept'        : 'Department',
        }
 
    def clean(self):
        cleaned = super().clean()
        s = cleaned.get('start_date')
        e = cleaned.get('end_date')
        if s and e and e < s:
            raise forms.ValidationError("End date must be after start date.")
        return cleaned
    
    
# =====================================================
# EMPLOYEE PROJECT
# =====================================================
class EmployeeProjectForm(forms.ModelForm):
    class Meta:
        model  = EmployeeProject
        fields = ['employee', 'project', 'assigned_date', 'role',
                  'approval_date', 'work_done', 'date_finish', 'remark']
        widgets = {
            'assigned_date': forms.DateInput(attrs={'type': 'date'}),
            'approval_date': forms.DateInput(attrs={'type': 'date'}),
            'date_finish'  : forms.DateInput(attrs={'type': 'date'}),
            'work_done'    : forms.Textarea(attrs={'rows': 3}),
            'remark'       : forms.Textarea(attrs={'rows': 2}),
        }



# # =====================================================
# # PROJECT ASSIGNING
# # =====================================================
# class EmployeeProjectForm(forms.ModelForm):
#     class Meta:
#         models = Project

# =====================================================
# ATTENDANCE
# =====================================================
class AttendanceForm(forms.ModelForm):
    STATUS_CHOICES = [
        ('', '-- Select Status --'),
        ('Present',  'Present'),
        ('Absent',   'Absent'),
        ('Half Day', 'Half Day'),
        ('On Leave', 'On Leave'),
    ]
 
    status = forms.ChoiceField(choices=STATUS_CHOICES)
 
    class Meta:
        model  = Attendance
        fields = ['employee', 'first_date', 'end_date', 'status']
        widgets = {
            'first_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_date'  : forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }
        labels = {
            'first_date': 'Check In',
            'end_date'  : 'Check Out',
        }
 
 
# =====================================================
# LEAVE REQUEST
# =====================================================
class LeaveRequestForm(forms.ModelForm):
    LEAVE_TYPES = [
        ('', '-- Select Leave Type --'),
        ('Sick Leave',      'Sick Leave'),
        ('Casual Leave',    'Casual Leave'),
        ('Earned Leave',    'Earned Leave'),
        ('Maternity Leave', 'Maternity Leave'),
        ('Other',           'Other'),
    ]
    STATUS_CHOICES = [
        ('Pending',  'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]
 
    leave_type = forms.ChoiceField(choices=LEAVE_TYPES)
    status     = forms.ChoiceField(choices=STATUS_CHOICES)
 
    class Meta:
        model  = LeaveRequest
        fields = ['employee', 'leave_type', 'start_date', 'end_date', 'status']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date'  : forms.DateInput(attrs={'type': 'date'}),
        }
 
    def clean(self):
        cleaned = super().clean()
        s = cleaned.get('start_date')
        e = cleaned.get('end_date')
        if s and e and e < s:
            raise forms.ValidationError("End date must be after start date.")
        return cleaned
    

