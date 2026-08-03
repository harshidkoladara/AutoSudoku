from django.db import models

class SessionSet(models.Model):
    pass

    def __str__(self):
        return str(self.id)