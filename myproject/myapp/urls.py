from django.urls import path
from . import views

urlpatterns = [

    # ── AUTH ────────────────────────────────────────────
    path('',          views.admin_login,    name='admin_login'),
    path('register/', views.admin_register, name='admin_register'),
    path('logout/',   views.admin_logout,   name='admin_logout'),

    # ── EMPLOYEE ────────────────────────────────────────
    path('employees/',                  views.emp_list,     name='emp_list'),
    path('employees/dashboard/',        views.emp_dashboard,name='emp_dashboard'),
    path('employees/register/',         views.emp_reg,      name='emp_reg'),
    path('employees/<int:pk>/',         views.emp_display,  name='emp_display'),
    path('employees/<int:pk>/edit/',    views.emp_edit,     name='emp_edit'),
    path('employees/<int:pk>/delete/',  views.emp_delete,   name='emp_delete'),
    
    # ── DEPARTMENT ──────────────────────────────────────
    path('departments/',                views.dept_list,    name='dept_list'),
    path('departments/add/',            views.dept_add,     name='dept_add'),
    path('departments/<int:pk>/edit/',  views.dept_edit,    name='dept_edit'),
    path('departments/<int:pk>/delete/',views.dept_delete,  name='dept_delete'),


    # ── PROJECT ─────────────────────────────────────────
    path('projects/',                   views.project_list,    name='project_list'),
    path('projects/add/',               views.project_add,     name='project_add'),
    path('projects/assign/',            views.project_assign,  name='project_assign'),
    path('projects/<int:pk>/',          views.project_display, name='project_display'),
    path('projects/<int:pk>/edit/',     views.project_edit,    name='project_edit'),
    path('projects/<int:pk>/delete/',   views.project_delete,  name='project_delete'),
    
    # ── ATTENDANCE ──────────────────────────────────────
    path('attendance/',                   views.attendance_list,   name='attendance_list'),
    path('attendance/add/',               views.attendance_add,    name='attendance_add'),
    path('attendance/<int:pk>/edit/',     views.attendance_edit,   name='attendance_edit'),
    path('attendance/<int:pk>/delete/',   views.attendance_delete, name='attendance_delete'),

    # ── LEAVE ───────────────────────────────────────────
    path('leave/',                   views.leave_list,   name='leave_list'),
    path('leave/add/',               views.leave_add,    name='leave_add'),
    path('leave/<int:pk>/edit/',     views.leave_edit,   name='leave_edit'),
    path('leave/<int:pk>/delete/',   views.leave_delete, name='leave_delete'),

]