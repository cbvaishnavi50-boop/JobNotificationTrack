from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Customer, JobApplication, JobNotification, SavedJob


@override_settings(ALLOWED_HOSTS=['testserver'])
class JobDetailActionTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            username='jobseeker',
            password='password',
            email='jobseeker@example.com',
            mobile='1234567890',
            address='Example address',
        )
        self.job = JobNotification.objects.create(
            job_title='Python Developer',
            company_name='TCS',
            company_website='https://www.tcs.com',
            job_description='Build software.',
            job_role='Backend Developer',
            required_skills='Python, Django',
            experience_required='2 years',
            job_location='Remote',
            salary_package='Negotiable',
            apply_link='https://www.tcs.com/careers',
        )
        session = self.client.session
        session['customer_id'] = self.customer.id
        session.save()

    def test_details_include_navigation_actions_and_company_logo(self):
        response = self.client.get(
            reverse('view_manage_job', args=[self.job.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Back to Jobs')
        self.assertContains(response, 'Saved Jobs')
        self.assertContains(response, 'My Applications')
        self.assertContains(response, 'Log Out')
        self.assertContains(response, reverse('jobseeker_home'))
        self.assertContains(response, 'Save / Bookmark Job')
        self.assertContains(response, 'Visit Company Portal')
        self.assertContains(response, 'https://cdn.simpleicons.org/tcs')

    def test_custom_company_logo_takes_precedence(self):
        self.job.company_logo = 'https://example.com/company-logo.png'
        self.job.save()

        response = self.client.get(
            reverse('view_manage_job', args=[self.job.id])
        )

        self.assertContains(response, 'https://example.com/company-logo.png')

    def test_bookmark_button_toggles_saved_job(self):
        url = reverse('toggle_saved_job', args=[self.job.id])

        response = self.client.post(url)
        self.assertRedirects(
            response,
            reverse('view_manage_job', args=[self.job.id])
        )
        self.assertTrue(
            SavedJob.objects.filter(customer=self.customer, job=self.job).exists()
        )
        saved_page = self.client.get(reverse('saved_jobs'))
        self.assertContains(saved_page, self.job.job_title)
        self.assertContains(saved_page, 'View Details')
        self.assertContains(saved_page, 'Apply Now')
        self.assertContains(saved_page, 'Remove')
        self.assertContains(saved_page, 'Review &amp; Apply to All Saved Jobs')

        response = self.client.post(url)
        self.assertRedirects(
            response,
            reverse('view_manage_job', args=[self.job.id])
        )
        self.assertFalse(
            SavedJob.objects.filter(customer=self.customer, job=self.job).exists()
        )

    def test_save_job_from_listings_displays_in_saved_jobs_table(self):
        home_response = self.client.get(reverse('jobseeker_home'))
        self.assertContains(home_response, 'SAVED JOBS')
        self.assertContains(home_response, 'Save Job')

        response = self.client.post(
            reverse('toggle_saved_job', args=[self.job.id]),
            {'return_to': reverse('jobseeker_home')}
        )
        self.assertRedirects(response, reverse('jobseeker_home'))
        self.assertTrue(
            SavedJob.objects.filter(customer=self.customer, job=self.job).exists()
        )

        saved_page = self.client.get(reverse('saved_jobs'))
        self.assertEqual(saved_page.status_code, 200)
        self.assertContains(saved_page, 'Bookmarked Job Notifications (1)')
        self.assertContains(saved_page, self.job.job_title)
        self.assertContains(saved_page, 'Role &amp; Location')

    def test_job_listing_search_matches_title_or_company(self):
        other_job = JobNotification.objects.create(
            job_title='Frontend Developer',
            company_name='Wipro',
            job_description='Build web apps.',
            job_role='Frontend Developer',
            required_skills='React',
            experience_required='3 years',
            job_location='Pune',
            salary_package='Negotiable',
        )

        title_response = self.client.get(
            reverse('jobseeker_home'),
            {'q': 'Python'}
        )
        self.assertContains(title_response, self.job.job_title)
        self.assertNotContains(title_response, other_job.job_title)
        self.assertContains(title_response, 'value="Python"')

        company_response = self.client.get(
            reverse('jobseeker_home'),
            {'q': 'Wipro'}
        )
        self.assertContains(company_response, other_job.job_title)
        self.assertNotContains(company_response, self.job.job_title)

    def test_remove_saved_job_and_apply_to_saved_jobs(self):
        SavedJob.objects.create(customer=self.customer, job=self.job)
        closed_job = JobNotification.objects.create(
            job_title='Closed Job',
            company_name='Other Company',
            job_description='No longer accepting applications.',
            job_role='Engineer',
            required_skills='Testing',
            experience_required='1 year',
            job_location='Remote',
            salary_package='Negotiable',
            job_status='Closed',
        )
        SavedJob.objects.create(customer=self.customer, job=closed_job)

        review_response = self.client.get(reverse('review_saved_jobs'))
        self.assertContains(review_response, self.job.job_title)
        self.assertContains(review_response, closed_job.job_title)

        response = self.client.post(reverse('apply_saved_jobs'))
        self.assertRedirects(response, reverse('my_applications'))
        self.assertTrue(
            JobApplication.objects.filter(
                job=self.job,
                applicant=self.customer
            ).exists()
        )
        self.assertFalse(
            JobApplication.objects.filter(
                job=closed_job,
                applicant=self.customer
            ).exists()
        )

        response = self.client.post(
            reverse('remove_saved_job', args=[closed_job.id])
        )
        self.assertRedirects(response, reverse('saved_jobs'))
        self.assertFalse(
            SavedJob.objects.filter(
                customer=self.customer,
                job=closed_job
            ).exists()
        )

    def test_my_applications_shows_only_current_customers_jobs(self):
        other_customer = Customer.objects.create(
            username='another-seeker',
            password='password',
            email='another@example.com',
            mobile='1234567891',
            address='Another address',
        )
        other_job = JobNotification.objects.create(
            job_title='Other Job',
            company_name='Other Company',
            job_description='A different job.',
            job_role='Engineer',
            required_skills='Testing',
            experience_required='1 year',
            job_location='Remote',
            salary_package='Negotiable',
        )
        JobApplication.objects.create(
            job=self.job,
            applicant=self.customer,
            applicant_email=self.customer.email,
            applicant_mobile=self.customer.mobile,
            applicant_address=self.customer.address,
        )
        JobApplication.objects.create(
            job=other_job,
            applicant=other_customer,
            applicant_email=other_customer.email,
            applicant_mobile=other_customer.mobile,
            applicant_address=other_customer.address,
        )

        response = self.client.get(reverse('my_applications'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.job.job_title)
        self.assertNotContains(response, other_job.job_title)
        self.assertContains(response, 'My Applications')

    def test_apply_action_returns_to_details_with_applied_state(self):
        response = self.client.post(
            reverse('apply_job', args=[self.job.id])
        )

        self.assertRedirects(
            response,
            reverse('view_manage_job', args=[self.job.id])
        )
        detail_response = self.client.get(
            reverse('view_manage_job', args=[self.job.id])
        )
        self.assertContains(detail_response, 'Already Applied')
