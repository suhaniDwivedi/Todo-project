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
    Evaluates whether the student has successfully included the authentication URLs
    in the main project's URL configuration.
    
    Returns:
        tuple: (bool, str) representing (is_pass, message)
    """
    try:
        setup_django()
    except Exception as e:
        return False, f"Failed to setup Django environment for testing. Ensure your settings.py is intact. Error: {str(e)}"
        
    from django.urls import reverse, NoReverseMatch
    
    try:
        # We attempt to reverse the URL names defined in authentication/urls.py.
        # If the student properly included them in the main urls.py, this will succeed.
        register_url = reverse('register')
        login_url = reverse('login')
        logout_url = reverse('logout')
        
    except NoReverseMatch:
        return False, "The authentication URLs are not accessible. Make sure to include the authentication app's URLs in the main project's urls.py."
    except Exception as e:
        return False, f"An unexpected error occurred while resolving URLs: {str(e)}"
        
    return True, "Authentication URLs are successfully included and resolvable in the main project."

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
