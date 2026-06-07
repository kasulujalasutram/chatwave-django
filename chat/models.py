from django.db import models


class Message(models.Model):
    """
    Persisted chat message stored in SQLite via Django ORM.
    """
    username  = models.CharField(max_length=50)
    content   = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f'[{self.timestamp:%H:%M}] {self.username}: {self.content[:40]}'

    def to_dict(self):
        return {
            'id':        self.pk,
            'username':  self.username,
            'content':   self.content,
            'timestamp': self.timestamp.strftime('%H:%M'),
        }