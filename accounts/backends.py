from django.contrib.auth.backends import ModelBackend
from accounts.models import MyUser

class EmpCodeBackend(ModelBackend):
    def authenticate(self, request, empcode=None, password=None, **kwargs):
        try:
            user = MyUser.objects.get(empcode=empcode)
            if user.check_password(password):
                return user
        except MyUser.DoesNotExist:
            return None