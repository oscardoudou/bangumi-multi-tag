from django.db import models
from tags.models import Tag, Category


class Marking(models.Model):
    subject = models.ForeignKey("subjects.Subject", on_delete=models.SET_NULL, null=True)
    tag = models.ForeignKey("tags.Tag", on_delete=models.SET_NULL, null=True)
    count = models.IntegerField(null=True, default=0)

    class Meta:
        unique_together = ('subject', 'tag')

    def __str__(self):
        return '{} is marked by {} people as {}'.format(
            self.subject.__represent__, self.count, self.tag.__represent__)


class Subject(models.Model):
    cat = models.IntegerField(null=False, choices=Category.choices)
    name = models.TextField(null=True)
    name_cn = models.TextField(null=True)
    release_date = models.DateTimeField(null=True)
    ranking = models.IntegerField(null=True)
    votes = models.IntegerField(null=True, default=0)
    rating = models.FloatField(null=True)
    tags = models.ManyToManyField(Tag, through='Marking')
    img_url = models.TextField(null=True)
    nsfw = models.BooleanField(null=True, default=False)

    @property
    def __represent__(self):
        return '{}-{} {}'.format(self.get_cat_display(), self.id, self.name)

    def __str__(self):
        return '{}-{} {} released_at {} ranks {} with rating {} from {} votes'.format(
            self.get_cat_display(), self.id, self.name, self.release_date, self.ranking, self.rating, self.votes
        )




