from .models import CartItem
from django.db.models import Sum

def cart_renderer(request):
    """
    Returns the total number of items in the cart.
    Supports both DB-based (authenticated) and session-based (guest) carts.
    """
    if request.user.is_authenticated:
        # Sum quantities from CartItem model for logged-in users
        result = CartItem.objects.filter(user=request.user).aggregate(total=Sum('quantity'))
        cart_count = result.get('total') or 0
    else:
        # Sum quantities from session for guests
        cart = request.session.get('cart', {})
        cart_count = sum(item.get('quantity', 0) for item in cart.values())
    
    return {
        'cart_count': cart_count,
        'has_cart_items': cart_count > 0
    }

def session_context(request):
    """
    Provides active session information globally across all page templates.
    Ensures session key is initialized and exposes user & session status.
    """
    if not hasattr(request, 'session'):
        return {}
    
    # Guarantee session key initialization
    if not request.session.session_key:
        request.session.create()
    
    session_key = request.session.session_key
    is_authenticated = request.user.is_authenticated if hasattr(request, 'user') else False
    session_user = request.user.username if is_authenticated else 'Guest'
    
    return {
        'session_key': session_key,
        'session_user': session_user,
        'is_session_authenticated': is_authenticated,
        'session_active': True,
        'session_cart': request.session.get('cart', {}),
    }



def demo_mode(request):
    """Flags for the hosted demo: a visible notice and on-page verification codes."""
    from django.conf import settings

    if not getattr(settings, 'DEMO_MODE', False):
        return {}
    return {
        'demo_mode': True,
        'demo_otp': request.session.get('demo_otp'),
    }
