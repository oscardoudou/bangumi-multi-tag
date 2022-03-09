from django.db import models


# Create your models here.
class Index(models.Model):
    id = models.IntegerField(primary_key=True)
    title = models.TextField(null=False)
    author_name = models.TextField(null=False)
    fav_cnt = models.IntegerField(null=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=False, db_index=True)
    description = models.TextField()

    class Meta:
        pass

    def __str__(self):
        return '{} {} created {}. Description: {}. Fav_cnt: {}'.format(
            self.created_at, self.author_name, self.title, self.description, self.fav_cnt
        )


class IndexSubject(models.Model):
    index = models.ForeignKey(Index, on_delete=models.SET_NULL, null=True)
    subject = models.IntegerField(null=True)
    subject_name = models.TextField()
    comment = models.TextField()

    class Meta:
        # no index_together required for postgres
        unique_together = (('index', 'subject'),)

    def __str__(self):
        return '{} comment: {}'.format(self.subject_name, self.comment)


