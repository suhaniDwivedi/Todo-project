import os
import sys
import uuid

def setup_django():
    """
    Sets up the Django environment so that the DRF APIClient can test endpoints.
    Assumes this script is located in yuvro_scoring_rules/sprint_4/ and the Django project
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
    Evaluates whether the student has successfully fixed the bug in CategorySerializer
    so that users are prevented from creating multiple categories with the exact same name.
    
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
        
        try:
            category_url = reverse('category-list')
        except NoReverseMatch:
            category_url = '/api/categories/'
            
        data = {'name': 'Duplicate Test Category'}
        
        # 1. Create the first category (should succeed)
        response1 = client.post(category_url, data, format='json')
        if response1.status_code != status.HTTP_201_CREATED:
            return False, f"Setup failure: Expected to create a new category but received status code {response1.status_code}."
            
        # 2. Attempt to create a SECOND category with the exact same name
        response2 = client.post(category_url, data, format='json')
        
        # If the bug is still present (validation disabled), the server allows the duplicate
        if response2.status_code == status.HTTP_201_CREATED:
            return False, "Validation failed: The API successfully created a second category with the exact same name! Make sure you uncommented the validation check in the serializer."
            
        # If the bug is fixed, it should raise a 400 Bad Request due to ValidationError
        if response2.status_code == status.HTTP_400_BAD_REQUEST:
            return True, "Success! The API properly rejected the duplicate category name with a validation error."
            
        # Catch-all for unexpected status codes
        return False, f"Unexpected response status code {response2.status_code} when attempting to create a duplicate category."
        
    except Exception as e:
        return False, f"An unexpected error occurred during evaluation: {str(e)}"
    finally:
        # Clean up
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
