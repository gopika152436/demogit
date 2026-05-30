from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Count, Q
from datetime import date
 
from .models import (Admin, Department, Employee, Project, 
                        EmployeeProject, EmployeeSalary, Attendance, LeaveRequest)
from .forms  import (AdminRegisterForm, AdminLoginForm, DepartmentForm, EmployeeForm, EmployeeProjectForm, 
                     ProjectForm, AttendanceForm, LeaveRequestForm)

 
 
# ─────────────────────────────────────────────
# DECORATOR: protect every view
# ─────────────────────────────────────────────
def login_required(fn):
    def wrapper(request, *args, **kwargs):
        if not request.session.get('admin_id'):
            messages.warning(request, 'Please login to continue.')
            return redirect('admin_login')  
        return fn(request, *args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper
 
 
# ═══════════════════════════════════════════════
# AUTH — REGISTER & LOGIN & LOGOUT
# ═══════════════════════════════════════════════
 
def admin_register(request):
   
    if request.session.get('admin_id'):
        return redirect('emp_dashboard')
 
    form = AdminRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Account created! Please login.')
        return redirect('admin_login')
 
    return render(request, 'admin_register.html', {'form': form})
 
 
def admin_login(request):
   
    if request.session.get('admin_id'):
        return redirect('emp_dashboard')
 
    form = AdminLoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        admin = form._admin
        request.session['admin_id']    = admin.admin_id
        request.session['admin_email'] = admin.email
        messages.success(request, f'Welcome, {admin.email}!')
        return redirect('emp_dashboard')
 
    return render(request, 'admin_login.html', {'form': form})
 
 
def admin_logout(request):
    request.session.flush()
    messages.info(request, 'You have been logged out.')
    return redirect('admin_login')


# ═══════════════════════════════════════════════
# EMPLOYEE — CRUD
# ═══════════════════════════════════════════════
 
@login_required
def emp_dashboard(request):
   
    today = date.today()
    context = {
        'total_employees'  : Employee.objects.count(),
        'total_departments': Department.objects.count(),
        'total_projects'   : Project.objects.count(),
        'pending_leaves'   : LeaveRequest.objects.filter(status='Pending').count(),
        'present_today'    : Attendance.objects.filter(
                                first_date__date=today, status='Present').count(),
        'recent_employees' : Employee.objects.select_related('dept').order_by('-hire_date')[:5],
        'recent_leaves'    : LeaveRequest.objects.select_related('employee')\
                                .filter(status='Pending')[:5],
    }
    return render(request, 'emp_dashboard.html', context)
 


@login_required
def emp_list(request):
   
    query   = request.GET.get('q', '')
    dept_id = request.GET.get('dept', '')
 
    employees = Employee.objects.select_related('dept').all()
 
    if query:
        employees = employees.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query)  |
            Q(email__icontains=query)
        )
    if dept_id:
        employees = employees.filter(dept_id=dept_id)
 
    departments = Department.objects.all()
    return render(request, 'emp_list.html', {
        'employees'  : employees,
        'departments': departments,
        'query'      : query,
        'dept_id'    : dept_id,
    })
 

@login_required
def emp_display(request, pk):
    
    emp        = get_object_or_404(Employee.objects.select_related('dept'), pk=pk)
    attendance = Attendance.objects.filter(employee=emp).order_by('-first_date')[:10]
    leaves     = LeaveRequest.objects.filter(employee=emp).order_by('-start_date')
    projects   = EmployeeProject.objects.filter(employee=emp).select_related('project')
    salaries   = EmployeeSalary.objects.filter(employee=emp)
 
    return render(request, 'emp_display.html', {
        'emp'       : emp,
        'attendance': attendance,
        'leaves'    : leaves,
        'projects'  : projects,
        'salaries'  : salaries,
    })
 
 
@login_required
def emp_reg(request):
   
    form = EmployeeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Employee registered successfully!')
        return redirect('emp_list')
    return render(request, 'emp_reg.html', {'form': form})
 
 
@login_required
def emp_edit(request, pk):
    emp  = get_object_or_404(Employee, pk=pk)
    form = EmployeeForm(request.POST or None, instance=emp)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Employee updated!')
        return redirect('emp_list')
    return render(request, 'emp_edit.html', {'form': form, 'emp': emp})

 
 
@login_required
def emp_delete(request, pk):
    emp = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        emp.delete()
        messages.success(request, 'Employee deleted.')
        return redirect('emp_list')
    return render(request, 'confirm_delete.html', {'obj': emp, 'type': 'Employee'})
 

 
# ═══════════════════════════════════════════════
# DEPARTMENT — CRUD
# ═══════════════════════════════════════════════
 
@login_required
def dept_list(request):
    depts = Department.objects.annotate(emp_count=Count('employees'))
    return render(request, 'dept_list.html', {'depts': depts})
 
 
@login_required
def dept_add(request):
    form = DepartmentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Department added!')
        return redirect('dept_list')
    return render(request, 'dept_form.html',
                  {'form': form, 'title': 'Add Department'})
 
 
@login_required
def dept_edit(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    form = DepartmentForm(request.POST or None, instance=dept)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Department updated!')
        return redirect('dept_list')
    return render(request, 'dept_form.html',
                  {'form': form, 'title': 'Edit Department', 'dept': dept})
 
 
@login_required
def dept_delete(request, pk):
    dept = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        dept.delete()
        messages.success(request, 'Department deleted.')
        return redirect('dept_list')
    return render(request, 'confirm_delete.html', {'obj': dept, 'type': 'Department'})


# ═══════════════════════════════════════════════
# PROJECT — CRUD
# ═══════════════════════════════════════════════
 
@login_required
def project_list(request):
    projects = Project.objects.select_related('dept').annotate(
        team_size=Count('project_employees')
    )
    return render(request, 'project_list.html', {'projects': projects})
 
 
@login_required
def project_display(request, pk):
    project = get_object_or_404(Project.objects.select_related('dept'), pk=pk)
    team    = EmployeeProject.objects.filter(project=project).select_related('employee')
    return render(request, 'project_display.html',
                  {'project': project, 'team': team})
 
 
@login_required
def project_add(request):
    form = ProjectForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Project created!')
        return redirect('project_list')
    return render(request, 'project_form.html',
                  {'form': form, 'title': 'Add Project'})
 
 
@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk)
    form    = ProjectForm(request.POST or None, instance=project)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Project updated!')
        return redirect('project_list')
    return render(request, 'project_form.html',
                  {'form': form, 'title': 'Edit Project', 'project': project})
 
 
@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == 'POST':
        project.delete()
        messages.success(request, 'Project deleted.')
        return redirect('project_list')
    return render(request, 'confirm_delete.html', {'obj': project, 'type': 'Project'})
 
 
@login_required
def project_assign(request):
    form = EmployeeProjectForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Employee assigned!')
        return redirect('project_list')
    return render(request, 'project_assign.html', {'form': form})


# @login_required
# def assignment_list(request):
#     assignment = Assignment.objects.select_related('dept').annotate(
#         team_size=Count('project_employees')
#     )
#     return render(request, 'assignment_list.html', {'Assignment': assignment})


# @login_required
# def assignment_edit(request, pk):
#     assignment = get_object_or_404(Assignment, pk=pk)
#     form    = ProjectForm(request.POST or None, instance=assignment)
#     if request.method == 'POST' and form.is_valid():
#         form.save()
#         messages.success(request, 'Assignment updated!')
#         return redirect('assignment_list')
#     return render(request, 'project_assign.html',
#                   {'form': form, 'title': 'Edit assignment', 'assignment': assignment})
 

 
# ═══════════════════════════════════════════════
# ATTENDANCE — CRUD
# ═══════════════════════════════════════════════
 
@login_required
def attendance_list(request):
    date_filter = request.GET.get('date', str(date.today()))
    records = Attendance.objects.filter(
        first_date__date=date_filter
    ).select_related('employee', 'employee__dept')
    return render(request, 'attendance_list.html', {
        'records'    : records,
        'date_filter': date_filter,
    })
 
 
@login_required
def attendance_add(request):
    form = AttendanceForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Attendance marked!')
        return redirect('attendance_list')
    return render(request, 'attendance_form.html',
                  {'form': form, 'title': 'Mark Attendance'})
 
 
@login_required
def attendance_edit(request, pk):
    record = get_object_or_404(Attendance, pk=pk)
    form   = AttendanceForm(request.POST or None, instance=record)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Attendance updated!')
        return redirect('attendance_list')
    return render(request, 'attendance_form.html',
                  {'form': form, 'title': 'Edit Attendance'})
 
 
@login_required
def attendance_delete(request, pk):
    record = get_object_or_404(Attendance, pk=pk)
    if request.method == 'POST':
        record.delete()
        messages.success(request, 'Record deleted.')
        return redirect('attendance_list')
    return render(request, 'confirm_delete.html', {'obj': record, 'type': 'Attendance'})
 

  
# ═══════════════════════════════════════════════
# LEAVE — CRUD
# ═══════════════════════════════════════════════
 
@login_required
def leave_list(request):
    status = request.GET.get('status', '')
    leaves = LeaveRequest.objects.select_related('employee').all()
    if status:
        leaves = leaves.filter(status=status)
    return render(request, 'leave_list.html',
                  {'leaves': leaves, 'status': status})
 
 
@login_required
def leave_add(request):
    form = LeaveRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Leave applied!')
        return redirect('leave_list')
    return render(request, 'leave_form.html',
                  {'form': form, 'title': 'Apply Leave'})
 
 
@login_required
def leave_edit(request, pk):
    leave = get_object_or_404(LeaveRequest, pk=pk)
    form  = LeaveRequestForm(request.POST or None, instance=leave)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Leave updated!')
        return redirect('leave_list')
    return render(request, 'leave_form.html',
                  {'form': form, 'title': 'Edit Leave'})
 
 
@login_required
def leave_delete(request, pk):
    leave = get_object_or_404(LeaveRequest, pk=pk)
    if request.method == 'POST':
        leave.delete()
        messages.success(request, 'Leave deleted.')
        return redirect('leave_list')
    return render(request, 'confirm_delete.html',
                  {'obj': leave, 'type': 'Leave Request'})