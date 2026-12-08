from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('open_signup/', views.open_signup, name='open_signup'),
    path('signup/', views.signup, name='signup'),
    path('open_signin/', views.open_signin, name='open_signin'),
    path('signin/', views.signin, name='signin'),
    path('signout/', views.signout, name='signout'),
    path('jobseeker_home/', views.jobseeker_home, name='jobseeker_home'),

    #admin urls
    path('admin_home', views.admin_home, name='admin_home'),
    path('open_add_job', views.open_add_job, name='open_add_job'),
    path('add_job', views.add_job, name='add_job'),
    path('show_job', views.show_job, name='show_job'),
    path('open_update_job/<int:job_id>', views.open_update_job, name='open_update_job'),
    path('update_job/<int:job_id>', views.update_job, name='update_job'),
    path('delete_job/<int:job_id>', views.delete_job, name='delete_job'),
    path('view_manage_job/<int:job_id>', views.view_manage_job, name='view_manage_job'),
    path('view_applications/', views.view_applications, name='view_applications'),
    path('apply_job/<int:job_id>/', views.apply_job, name='apply_job'),
    path('saved_jobs/', views.saved_jobs, name='saved_jobs'),
    path('saved_jobs/remove/<int:job_id>/', views.remove_saved_job, name='remove_saved_job'),
    path('saved_jobs/review/', views.review_saved_jobs, name='review_saved_jobs'),
    path('saved_jobs/apply/', views.apply_saved_jobs, name='apply_saved_jobs'),
    path('my_applications/', views.my_applications, name='my_applications'),
    path('toggle_saved_job/<int:job_id>/', views.toggle_saved_job, name='toggle_saved_job'),
]