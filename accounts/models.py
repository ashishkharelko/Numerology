from dateutil.relativedelta import relativedelta
from datetime import date
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models

# Custom Manager for MyUser
class MyUserManager(BaseUserManager):
    def create_user(self, empcode, name, email, dob, doj, password=None):
        if not empcode:
            raise ValueError("Employees must have an Employee Code")
        email = self.normalize_email(email)
        user = self.model(empcode=empcode, name=name, email=email, dob=dob, doj=doj)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, empcode, name, email, dob, doj, password):
        user = self.create_user(empcode, name, email, dob, doj, password)
        user.is_admin = True
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user

# Employee Model
class MyUser(AbstractBaseUser, PermissionsMixin):
    empcode = models.IntegerField(unique=True,verbose_name="Emp Code")  # Used for login
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    dob = models.DateField()
    doj = models.DateField()
    

    # Permissions
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_admin = models.BooleanField(default=False)

    objects = MyUserManager()

    USERNAME_FIELD = 'empcode'  # Use empcode for login
    REQUIRED_FIELDS = ['name', 'email', 'dob', 'doj']

    @property
    def age(self):
        today = date.today()
        if self.dob:
            delta = relativedelta(today,self.dob)
            return f"{delta.years} year(s) {delta.months} month(s), {delta.days} day(s)"
        return "N/A"
    
    @property
    def service_length(self):
        today = date.today()
        if self.doj:
            delta=relativedelta(today, self.doj)
            return f"{delta.years} year(s), {delta.months} month(s), {delta.days} day(s)"
        return "N/A"
    

    @property
    def remaining_service(self):
        # Retirement is at 60 years of age
        retirement_date = self.dob + relativedelta(years=58)
        today = date.today()

        if retirement_date <= today:
            return "Already retired"

        delta = relativedelta(retirement_date, today)
        return f"{delta.years} years, {delta.months} months, {delta.days} days"
    
    def __str__(self):
        return f"{self.empcode} - {self.name}"

    class Meta:
        verbose_name = "MyUser"
        verbose_name_plural = "MyUsers"
