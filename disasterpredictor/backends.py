from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model

User = get_user_model()

class EmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or not password:
            return None
        email = username.strip()
        user = User.objects.filter(email__iexact=email).first()
        if user is not None and user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
