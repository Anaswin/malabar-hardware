from django.utils.deprecation import MiddlewareMixin

class SessionInitializationMiddleware(MiddlewareMixin):
    """
    Middleware to ensure every incoming HTTP request auto-initializes a Django session
    and guarantees request.session has a valid session_key.
    """
    def process_request(self, request):
        if hasattr(request, 'session') and not request.session.session_key:
            # Force creation of a session key if one doesn't exist
            request.session.create()
            request.session.modified = True
