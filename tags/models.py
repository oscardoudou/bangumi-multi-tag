from django.db import models


class Category(models.IntegerChoices):
    BOOK = 1, 'Book'
    ANIME = 2, 'Anime'
    MUSIC = 3, 'Music'
    GAME = 4, 'Game'
    READ = 6, 'Real'


class Tag(models.Model):
    cat = models.IntegerField(null=False, choices=Category.choices)
    name = models.TextField()
    count = models.IntegerField(null=True, default=1)

    class Meta:
        index_together = (('cat', 'count'),)
        unique_together = (('name', 'cat'),)

    @property
    def __represent__(self):
        return '{} Tag {}'.format(self.get_cat_display(), self.name)

    def __str__(self):
        return '{} Tag {} referenced by {} subjects'.format(
            self.get_cat_display(), self.name, self.count
        )

