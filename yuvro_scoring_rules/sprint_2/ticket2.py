import os
import sys
import uuid

def setup_django():
    """
    Sets up the Django environment so that the DRF APIClient can test endpoints.
    Assumes this script is located in yuvro_scoring_rules/sprint_2/ and the Django project
    root is in todo_debug_lab/.
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(current_dir, '..', '..', 'todo_debug_lab'))
    
    if project_root not in sys.path:
        sys.path.append(project_root)
    
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'todo_debug_lab.settings')
    
    import django
    django.setup()

def evaluate():
    """
    Evaluates whether the student has successfully fixed the bug in CategoryViewSet
    so that categories are successfully saved and associated with the logged-in user.
    
    Returns:
        tuple: (bool, str) representing (is_pass, message)
    """
    try:
        setup_django()
    except Exception as e:
        return False, f"Failed to setup Django environment for testing. Ensure your settings.py is intact. Error: {str(e)}"
        
    from django.urls import reverse, NoReverseMatch
    from rest_framework.test import APIClient
    from rest_framework import status
    from django.contrib.auth.models import User
    
    # Create a unique temporary user to avoid conflicts
    test_username = f"testuser_{uuid.uuid4().hex[:8]}"
    try:
        user = User.objects.create_user(username=test_username, password='password123')
    except Exception as e:
        return False, f"Environment error: Failed to create test user in the database. {str(e)}"
        
    try:
        client = APIClient()
        client.force_authenticate(user=user)
        
        # In DRF, viewsets registered with basename='category' have the list endpoint named 'category-list'
        try:
            category_url = reverse('category-list')
        except NoReverseMatch:
            # Fallback to the hardcoded path if URL resolution fails
            category_url = '/api/categories/'
            
        # Attempt to create a category
        data = {'name': 'Test Scoring Category'}
        response = client.post(category_url, data, format='json')
        
        # If the endpoint cannot be found
        if response.status_code == status.HTTP_404_NOT_FOUND:
            return False, "The categories endpoint could not be found (404). Check if your routing is intact."
        
        # If the bug is still present (serializer.save() without user),
        # Django will throw an IntegrityError (NOT NULL constraint failed) causing a 500.
        if response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR:
            return False, "Failed to create category. A server error occurred, likely because the category is not being associated with the logged-in user."
            
        # If the bug is fixed (serializer.save(user=self.request.user)),
        # the category will be successfully created.
        if response.status_code == status.HTTP_201_CREATED:
            return True, "Category was created successfully and is properly associated with the user."
            
        # Catch-all for unexpected status codes
        return False, f"Failed to create category. Unexpected response status code {response.status_code}."
        
    except Exception as e:
        return False, f"An unexpected error occurred during evaluation: {str(e)}"
    finally:
        # Always clean up the temporary user
        try:
            user.delete()
        except Exception:
            pass

if __name__ == "__main__":
    success, message = evaluate()
    if success:
        print("PASS")
        print(message)
        sys.exit(0)
    else:
        print("FAIL")
        print(message)
        sys.exit(1)
