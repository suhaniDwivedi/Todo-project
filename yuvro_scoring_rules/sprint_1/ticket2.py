import os
import sys

def setup_django():
    """
    Sets up the Django environment so that URL resolution can be tested standalone.
    Assumes this script is located in scoring_rule/sprint_1/ and the Django project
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
    Evaluates whether the student has successfully added the logout URL
    in the authentication app's URL configuration (authentication/urls.py).
    
    Returns:
        tuple: (bool, str) representing (is_pass, message)
    """
    try:
        setup_django()
    except Exception as e:
        return False, f"Failed to setup Django environment for testing. Ensure your settings.py is intact. Error: {str(e)}"
        
    from django.urls import reverse, NoReverseMatch
    
    try:
        # By passing urlconf='authentication.urls', we check specifically if the URL exists
        # within that file, bypassing any potential issues in the root urls.py.
        # This isolates the test to only the authentication app's URLs.
        logout_url = reverse('logout', urlconf='authentication.urls')
    except NoReverseMatch:
        return False, "The logout URL pattern is missing. Make sure to add the path for 'logout' mapping to LogoutView in authentication/urls.py."
    except Exception as e:
        return False, f"An unexpected error occurred while resolving the URL: {str(e)}"
        
    return True, "The logout URL is successfully configured in authentication/urls.py."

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
