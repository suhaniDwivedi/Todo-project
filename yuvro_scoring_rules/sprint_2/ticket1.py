import os
import sys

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
    Evaluates whether the student has successfully fixed the bug in RegisterView
    so that unauthenticated users can access the registration endpoint.
    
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
    
    try:
        # Determine the correct URL for the register endpoint
        try:
            register_url = reverse('register')
        except NoReverseMatch:
            # Fallback to the hardcoded path if URL resolution fails
            register_url = '/api/auth/register/'
            
        client = APIClient()
        
        # We send an unauthenticated POST request with empty data.
        response = client.post(register_url, {}, format='json')
        
        # If the endpoint cannot be found, they likely reverted Sprint 1 fixes.
        if response.status_code == status.HTTP_404_NOT_FOUND:
            return False, "The registration endpoint could not be found (404). Ensure that the authentication URLs are properly included in the project's urls.py."
        
        # If the bug is still present (permission_classes = [IsAuthenticated]),
        # DRF will reject the request due to lack of authentication.
        if response.status_code in [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]:
            return False, "The registration endpoint is blocking unauthenticated users. Check the permissions applied to the RegisterView."
            
        # If the bug is fixed (permission_classes = [AllowAny]), the request passes the
        # permission check. Because we sent empty data, it will fail serializer validation.
        if response.status_code == status.HTTP_400_BAD_REQUEST:
            return True, "Registration endpoint correctly allows unauthenticated access."
            
        # In the unlikely event they provide defaults and it succeeds
        if response.status_code == status.HTTP_201_CREATED:
            return True, "Registration endpoint correctly allows unauthenticated access."
            
        # Catch-all for unexpected status codes
        return False, f"Unexpected response status code {response.status_code} when attempting to register."
        
    except Exception as e:
        return False, f"An unexpected error occurred during evaluation: {str(e)}"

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
