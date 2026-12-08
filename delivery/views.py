
from urllib.parse import urlencode, urlparse

from django.http import HttpResponse, HttpResponseNotAllowed
from django.shortcuts import redirect,render,get_object_or_404
from django.urls import reverse
from django.db.models import Q
from .models import Customer, JobNotification, JobApplication, SavedJob, DEFAULT_COMPANY_LOGO

COMPANY_LOGOS = {
    'tcs': 'https://cdn.simpleicons.org/tcs',
    'tata consultancy services': 'https://cdn.simpleicons.org/tcs',
    'wipro': 'https://cdn.simpleicons.org/wipro',
    'accenture': 'https://cdn.simpleicons.org/accenture',
    'cognizant': 'https://www.google.com/s2/favicons?domain=cognizant.com&sz=128',
    'cognizant technology solutions': 'https://www.google.com/s2/favicons?domain=cognizant.com&sz=128',
}

def _company_logo_for_job(job):
    company_key = job.company_name.strip().casefold()
    if job.company_logo and job.company_logo != DEFAULT_COMPANY_LOGO:
        return job.company_logo
    if company_key in COMPANY_LOGOS:
        return COMPANY_LOGOS[company_key]

    company_domain = urlparse(job.company_website).hostname
    return (
        'https://www.google.com/s2/favicons'
        f'?{urlencode({"domain": company_domain, "sz": 128})}'
        if company_domain else ''
    )


def _jobs_with_company_logos(jobs):
    for job in jobs:
        job.display_logo = _company_logo_for_job(job)
    return jobs


def index(request):
    return render(request, 'delivery/index.html')

def open_signup(request):
    return render(request, 'delivery/signup.html')

def signup(request):
    if request.method=='POST':
        username=request.POST.get('username')
        password=request.POST.get('password')
        email=request.POST.get('email')
        mobile=request.POST.get('mobile')
        address=request.POST.get('address')
        try:
            Customer.objects.get(username=username)
            return HttpResponse("Duplicate username")
        
        except:
            Customer.objects.create(
                username=username,
                password=password,
                email=email,
                mobile=mobile,
                address=address
            )
        return render(request, 'delivery/signin.html')
    return HttpResponse("Invalid Request")

def open_signin(request):
    return render(request, 'delivery/signin.html')



def signin(request):

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        try:
            customer = Customer.objects.get(
                username=username,
                password=password
            )

            # Store logged-in customer ID in session
            request.session['customer_id'] = customer.id

            if username.lower() == 'admin':

                return redirect('admin_home')

            else:

                return redirect('jobseeker_home')

        except Customer.DoesNotExist:

            return HttpResponse(
                "Please Signup before Signin"
            )

    return HttpResponse("Invalid Request")

def signout(request):
    request.session.flush()
    return redirect('open_signin')


def jobseeker_home(request):
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('open_signin')

    customer = get_object_or_404(Customer, id=customer_id)
    q = request.GET.get('q', '').strip()
    location = request.GET.get('location', '').strip()
    skills = request.GET.get('skills', '').strip()
    experience = request.GET.get('experience', '').strip()
    employment_type = request.GET.get('employment_type', '').strip()

    jobs = JobNotification.objects.all()
    if q:
        jobs = jobs.filter(
            Q(job_title__icontains=q) | Q(company_name__icontains=q)
        )
    if location:
        jobs = jobs.filter(job_location__icontains=location)
    if skills:
        jobs = jobs.filter(required_skills__icontains=skills)
    if experience:
        jobs = jobs.filter(experience_required__icontains=experience)
    if employment_type:
        jobs = jobs.filter(employment_type=employment_type)

    jobs = _jobs_with_company_logos(jobs)
    return render(
        request,
        'delivery/jobseeker_home.html',
        {
            'jobList': jobs,
            'username': customer.username,
            'q': q,
            'location': location,
            'skills': skills,
            'experience': experience,
            'employment_type': employment_type,
            'saved_job_ids': set(
                SavedJob.objects.filter(customer=customer).values_list('job_id', flat=True)
            ),
        }
    )


def open_add_job(request):

    company_name = request.GET.get('company', '')

    return render(
        request,
        'delivery/add_job.html',
        {'company_name': company_name}
    )

def add_job(request):

    if request.method == 'POST':

        job_title = request.POST.get('job_title')
        company_name = request.POST.get('company_name')
        company_website = request.POST.get('company_website', '').strip()
        company_logo = request.POST.get('company_logo', '').strip()
        job_description = request.POST.get('job_description')
        job_role = request.POST.get('job_role')
        required_skills = request.POST.get('required_skills')
        experience_required = request.POST.get('experience_required')
        job_location = request.POST.get('job_location')
        employment_type = request.POST.get('employment_type')
        salary_package = request.POST.get('salary_package')
        number_of_openings = request.POST.get('number_of_openings')
        application_deadline = request.POST.get('application_deadline')
        apply_link = request.POST.get('apply_link')

        JobNotification.objects.create(
            job_title=job_title,
            company_name=company_name,
            company_website=company_website,
            company_logo=company_logo or DEFAULT_COMPANY_LOGO,
            job_description=job_description,
            job_role=job_role,
            required_skills=required_skills,
            experience_required=experience_required,
            job_location=job_location,
            employment_type=employment_type,
            salary_package=salary_package,
            number_of_openings=number_of_openings,
            application_deadline=application_deadline,
            apply_link=apply_link,
        )

        return HttpResponse(
            "Job notification added successfully!"
        )

    return redirect('open_add_job')



def admin_home(request):

    total_jobs = JobNotification.objects.count()

    active_jobs = JobNotification.objects.filter(
        job_status__iexact='Active'
    ).count()

    applications_received = JobApplication.objects.count()

    registered_job_seekers = Customer.objects.exclude(
        username__iexact='admin'
    ).count()

    context = {
        'total_jobs': total_jobs,
        'active_jobs': active_jobs,
        'applications_received': applications_received,
        'registered_job_seekers': registered_job_seekers,
    }

    return render(
        request,
        'delivery/admin_home.html',
        context
    )

def show_job(request):
    jobs=JobNotification.objects.all()
    return render(request, 'delivery/show_job.html', {'jobList': jobs})

def open_update_job(request, job_id):
    try:
        job=JobNotification.objects.get(id=job_id)
        return render(request, 'delivery/update_job.html', {'job': job})
    except JobNotification.DoesNotExist:
        return HttpResponse("Job Not Found.")

def update_job(request, job_id):
    try:
        job=JobNotification.objects.get(id=job_id)
        if request.method == 'POST':
            job.job_title = request.POST.get('job_title')
            job.company_name = request.POST.get('company_name')
            job.company_website = request.POST.get('company_website', '').strip()
            job.company_logo = request.POST.get('company_logo', '').strip() or DEFAULT_COMPANY_LOGO
            job.job_description = request.POST.get('job_description')
            job.job_role = request.POST.get('job_role')
            job.required_skills = request.POST.get('required_skills')
            job.experience_required = request.POST.get('experience_required')
            job.job_location = request.POST.get('job_location')
            job.employment_type = request.POST.get('employment_type')
            job.salary_package = request.POST.get('salary_package')
            job.number_of_openings = request.POST.get('number_of_openings')
            job.application_deadline = request.POST.get('application_deadline')
            job.apply_link = request.POST.get('apply_link')
            job.save()
            return redirect('show_job')
    except JobNotification.DoesNotExist:
        return HttpResponse("Job Not Found.")

def delete_job(request, job_id):
    try:
        job = JobNotification.objects.get(id=job_id)
        job.delete()
        return redirect('show_job')

    except JobNotification.DoesNotExist:
        return HttpResponse("Job Not Found.")

def view_manage_job(request, job_id):
    job = get_object_or_404(
        JobNotification,
        id=job_id
    )
    customer = Customer.objects.filter(
        id=request.session.get('customer_id')
    ).first()
    job.display_logo = _company_logo_for_job(job)

    return render(
        request,
        'delivery/view_manage_job.html',
        {
            'job': job,
            'username': customer.username if customer else '',
            'has_applied': (
                JobApplication.objects.filter(job=job, applicant=customer).exists()
                if customer else False
            ),
            'is_saved': (
                SavedJob.objects.filter(job=job, customer=customer).exists()
                if customer else False
            ),
        }
    )

def saved_jobs(request):
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('open_signin')

    customer = get_object_or_404(Customer, id=customer_id)
    saved_jobs = SavedJob.objects.filter(
        customer=customer
    ).select_related('job').order_by('-saved_at')
    for saved_job in saved_jobs:
        saved_job.job.display_logo = _company_logo_for_job(saved_job.job)
    applied_job_ids = set(
        JobApplication.objects.filter(
            applicant=customer
        ).values_list('job_id', flat=True)
    )

    return render(
        request,
        'delivery/saved_jobs.html',
        {
            'saved_jobs': saved_jobs,
            'applied_job_ids': applied_job_ids,
            'username': customer.username,
        }
    )


def remove_saved_job(request, job_id):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('open_signin')

    customer = get_object_or_404(Customer, id=customer_id)
    job = get_object_or_404(JobNotification, id=job_id)
    SavedJob.objects.filter(customer=customer, job=job).delete()
    return redirect('saved_jobs')


def review_saved_jobs(request):
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('open_signin')

    customer = get_object_or_404(Customer, id=customer_id)
    saved_jobs = SavedJob.objects.filter(
        customer=customer
    ).select_related('job').order_by('-saved_at')
    for saved_job in saved_jobs:
        saved_job.job.display_logo = _company_logo_for_job(saved_job.job)
    applied_job_ids = set(
        JobApplication.objects.filter(
            applicant=customer
        ).values_list('job_id', flat=True)
    )

    return render(
        request,
        'delivery/review_saved_jobs.html',
        {
            'saved_jobs': saved_jobs,
            'applied_job_ids': applied_job_ids,
            'username': customer.username,
        }
    )


def apply_saved_jobs(request):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('open_signin')

    customer = get_object_or_404(Customer, id=customer_id)
    saved_jobs = SavedJob.objects.filter(
        customer=customer,
        job__job_status__iexact='Active'
    ).select_related('job')
    for saved_job in saved_jobs:
        JobApplication.objects.get_or_create(
            job=saved_job.job,
            applicant=customer,
            defaults={
                'applicant_email': customer.email,
                'applicant_mobile': customer.mobile,
                'applicant_address': customer.address,
            }
        )

    return redirect('my_applications')


def my_applications(request):
    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('open_signin')

    customer = get_object_or_404(Customer, id=customer_id)
    applications = JobApplication.objects.filter(
        applicant=customer
    ).select_related('job').order_by('-applied_at')
    for application in applications:
        application.job.display_logo = _company_logo_for_job(application.job)

    return render(
        request,
        'delivery/my_applications.html',
        {'applications': applications}
    )


def toggle_saved_job(request, job_id):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    customer_id = request.session.get('customer_id')
    if not customer_id:
        return redirect('open_signin')

    customer = get_object_or_404(Customer, id=customer_id)
    job = get_object_or_404(JobNotification, id=job_id)
    saved_job, created = SavedJob.objects.get_or_create(
        customer=customer,
        job=job
    )
    if not created:
        saved_job.delete()

    if request.POST.get('return_to') == reverse('jobseeker_home'):
        return redirect('jobseeker_home')

    return redirect('view_manage_job', job_id=job_id)


def view_applications(request):

    applications = JobApplication.objects.select_related(
        'job',
        'applicant'
    ).order_by('-applied_at')

    return render(
        request,
        'delivery/view_applications.html',
        {'applications': applications}
    )

def apply_job(request, job_id):

    if request.method == 'POST':

        customer_id = request.session.get('customer_id')

        if not customer_id:
            return redirect('open_signin')

        customer = get_object_or_404(
            Customer,
            id=customer_id
        )

        job = get_object_or_404(
            JobNotification,
            id=job_id
        )

        JobApplication.objects.get_or_create(
            job=job,
            applicant=customer,
            defaults={
                'applicant_email': customer.email,
                'applicant_mobile': customer.mobile,
                'applicant_address': customer.address,
            }
        )

        return redirect('view_manage_job', job_id=job_id)

    return HttpResponse("Invalid Request")



