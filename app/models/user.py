from tortoise import fields

from app.models import TimestampMixin


class User(TimestampMixin):
    id = fields.UUIDField(primary_key=True)
    email = fields.CharField(max_length=255, unique=True, db_index=True)
    username = fields.CharField(max_length=50, unique=True)
    password_hash = fields.CharField(max_length=128)

    owned_projects: fields.ReverseRelation["Project"]
    member_projects: fields.ManyToManyRelation["Project"]
    reported_issues: fields.ReverseRelation["Issue"]
    assigned_issues: fields.ReverseRelation["Issue"]
    activities: fields.ReverseRelation["IssueActivity"]

    class Meta:
        table = "users"

    def __str__(self) -> str:
        return self.username
