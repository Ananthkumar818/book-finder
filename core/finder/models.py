from django.db import models


class Book(models.Model):
    olid = models.CharField(max_length=50, unique=True)
    title = models.CharField(max_length=400)
    authors = models.CharField(max_length=400, blank=True)
    cover = models.URLField(blank=True)
    added_at = models.DateTimeField(auto_now_add=True)


def __str__(self):
    return self.title

# Create your models here.
