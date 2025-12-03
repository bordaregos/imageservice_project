from django.db import models

class Image(models.Model):
    name = models.CharField(max_length=255)
    path = models.ImageField(upload_to='uploads/')
    size = models.PositiveIntegerField()
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name
